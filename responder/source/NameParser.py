import pymorphy2

class NameParser:

    def __init__(self) -> None:
        self.morph = pymorphy2.MorphAnalyzer(path='dicts')

    def get_name(self, name) -> str:
        if name is None or name.isspace() or name == '':
            return ''
        name = name.split()[0]
        for res in self.morph.parse(name):
            if 'Name' in res.tag:
                return name[0].upper() + name[1:]
        return ''