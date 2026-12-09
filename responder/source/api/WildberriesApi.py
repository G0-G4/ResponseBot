import datetime
import json
import logging
import time
from typing import Generator

import requests

from source.Api import Api, NonRetryableApiError
from source.Comment import Comment

logger = logging.getLogger('source')

# Feedbacks and Questions, personal/service token:
# 3 req/s, interval 333 ms, burst 6.
# https://dev.wildberries.ru/docs/openapi/user-communication
WB_HTTP_INTERVAL = 0.4
WB_HTTP_TIMEOUT = 30
WB_429_MAX_ATTEMPTS = 6
WB_429_WAIT_CAP = 120
# 5xx and network errors (timeout, connection reset) are retried fewer
# times than 429: unlike a rate limit, WB gives no hint when it recovers.
WB_TRANSIENT_MAX_ATTEMPTS = 3

# WB sends createdDate both with and without fractional seconds
# ("2026-10-01T06:59:17Z" and "2026-10-01T06:59:17.383Z"); fromisoformat
# (Python 3.11+) accepts both, like Go's time.RFC3339 does.
def parse_wb_date(value: str) -> datetime.datetime:
    date = datetime.datetime.fromisoformat(value)
    if date.tzinfo is None:
        # .timestamp() would silently treat it as local time.
        raise ValueError(f"wildberries date has no timezone: {value!r}")
    return date


class WildberriesApi(Api):

    def __init__(self, args):
        self.base = 'https://feedbacks-api.wildberries.ru'
        self.sleep = args.shortsleep
        self.session = requests.Session()
        self.end_time = time.time() - args.days * 24 * 60 * 60
        self.days = args.days
        self.answer_url = self.base + '/api/v1/feedbacks/answer'
        self.apikey = args.apikey
        self.headers = {
            'Authorization': args.apikey,
            'Content-Type': 'application/json'
        }
        self._last_request_at = 0.0

    def comments(self) -> Generator[Comment, None, None]:
        for comment in self.iterate_comments():
            yield comment
            time.sleep(self.sleep)
        if self.days <= 0:
            logger.info('архив WB пропущен (--days 0)')
            return
        try:
            for comment in self.iterate_archive():
                yield comment
                time.sleep(self.sleep)
        except Exception:
            logger.exception('не удалось полностью обойти архив WB, новые отзывы уже обработаны')

    def iterate_archive(self) -> Generator[Comment, None, None]:
        skip = 0
        take = 100
        url = self.base + '/api/v1/feedbacks/archive'
        run = True
        while run:
            body = self._request('GET', url, params={'order': 'dateDesc', 'skip': skip, 'take': take})
            page = self._feedbacks(body)
            if not page:
                break
            for feedback in page:
                date = int(parse_wb_date(feedback['createdDate']).timestamp())
                if date < self.end_time:
                    logger.info(
                        'feedback older then ' + str(self.days) + ' days. created at ' + feedback['createdDate'])
                    run = False
                    break
                comment = self.__feedback_to_comment(feedback)
                if feedback['answer'] is not None:
                    comment.answer = feedback['answer']['text']
                    logger.debug('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment
            skip += take

    def iterate_comments(self) -> Generator[Comment, None, None]:
        take = 100
        url = self.base + '/api/v1/feedbacks'
        seen = set()
        while True:
            body = self._request(
                'GET', url,
                params={'isAnswered': 'false', 'order': 'dateDesc', 'skip': 0, 'take': take})
            page = self._feedbacks(body)
            if not page:
                break
            new_in_page = 0
            for feedback in page:
                fid = feedback['id']
                if fid in seen:
                    continue
                seen.add(fid)
                new_in_page += 1
                comment = self.__feedback_to_comment(feedback)
                if feedback['answer'] is not None:
                    comment.answer = feedback['answer']['text']
                    logger.debug('отзыв уже обработан.\n' + str(comment))
                    continue
                yield comment
            if new_in_page == 0:
                break

    def __feedback_to_comment(self, feedback: dict) -> Comment:
        return Comment(
            article=feedback['productDetails']['supplierArticle'],
            star=feedback['productValuation'],
            comment=feedback['text'].strip() if feedback['text'] else '',
            answer=None,
            date=int(parse_wb_date(feedback['createdDate']).timestamp()),
            name=feedback['productDetails']['productName'],
            shop='wildberries',
            client_name=feedback['userName'],
            status='normal',
            helper_id=feedback['id']
        )

    def answer(self, comment: Comment):
        payload = json.dumps({
            'id': comment.helper_id,
            'text': comment.answer
        })
        self._request('PATCH', self.answer_url, data=payload)

    def _feedbacks(self, body: dict):
        data = body.get('data') if isinstance(body, dict) else None
        if not isinstance(data, dict):
            raise Exception(f'WB API: нет data в ответе: {body}')
        return data.get('feedbacks') or []

    def _request(self, method: str, url: str, **kwargs):
        rate_limited = 0
        transient = 0
        while True:
            self._wait_interval()
            try:
                response = self.session.request(
                    method, url, headers=self.headers, timeout=WB_HTTP_TIMEOUT, **kwargs)
            except (requests.ConnectionError, requests.Timeout) as e:
                self._last_request_at = time.time()
                transient += 1
                if transient >= WB_TRANSIENT_MAX_ATTEMPTS:
                    raise NonRetryableApiError(
                        f'WB API: нет ответа после {transient} попыток: {e}') from e
                wait = float(2 ** transient)
                logger.warning('WB API: нет ответа (%s), жду %sс (попытка %s/%s)',
                               e, wait, transient, WB_TRANSIENT_MAX_ATTEMPTS)
                time.sleep(wait)
                continue
            self._last_request_at = time.time()
            logger.info(response)
            if response.status_code == 429:
                rate_limited += 1
                if rate_limited >= WB_429_MAX_ATTEMPTS:
                    raise NonRetryableApiError(
                        f'WB API: превышен лимит запросов после {rate_limited} попыток (429)')
                wait = self._retry_wait(response, rate_limited)
                logger.warning(
                    'WB 429 Too Many Requests, жду %sс (попытка %s/%s)',
                    wait, rate_limited, WB_429_MAX_ATTEMPTS)
                time.sleep(wait)
                continue
            if response.status_code >= 500:
                transient += 1
                if transient >= WB_TRANSIENT_MAX_ATTEMPTS:
                    raise NonRetryableApiError(
                        f'WB API {response.status_code} после {transient} попыток: {response.text}')
                wait = float(2 ** transient)
                logger.warning('WB API %s, жду %sс (попытка %s/%s)',
                               response.status_code, wait, transient, WB_TRANSIENT_MAX_ATTEMPTS)
                time.sleep(wait)
                continue
            if response.status_code >= 300:
                raise NonRetryableApiError(f'WB API {response.status_code}: {response.text}')
            self._maybe_wait_for_bucket(response)
            if not response.content:
                return {}
            try:
                body = response.json()
            except Exception:
                raise Exception(f'WB API invalid json: {response.text}')
            logger.debug(body)
            return body

    def _wait_interval(self):
        elapsed = time.time() - self._last_request_at
        if elapsed < WB_HTTP_INTERVAL:
            time.sleep(WB_HTTP_INTERVAL - elapsed)

    def _retry_wait(self, response, attempt: int) -> float:
        raw = response.headers.get('X-Ratelimit-Retry') or response.headers.get('Retry-After')
        try:
            wait = float(raw) if raw is not None else float(2 ** attempt)
        except (TypeError, ValueError):
            wait = float(2 ** attempt)
        return min(max(wait, WB_HTTP_INTERVAL), WB_429_WAIT_CAP)

    def _maybe_wait_for_bucket(self, response):
        remaining = response.headers.get('X-Ratelimit-Remaining')
        try:
            if remaining is not None and int(remaining) == 0:
                reset = float(response.headers.get('X-Ratelimit-Reset') or WB_HTTP_INTERVAL)
                time.sleep(min(reset, WB_429_WAIT_CAP))
        except (TypeError, ValueError):
            pass
