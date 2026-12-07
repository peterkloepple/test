class _Any(object):
    def __init__(self, *a, **k): pass
    def __getattr__(self, n): return _Any()
    def __call__(self, *a, **k): return _Any()
    def __iter__(self): return iter(())
    def __bool__(self): return False
Qt = _Any()
Signal = Slot = _Any
class QAbstractItemView(_Any): pass
class QAbstractTableModel(_Any): pass
class QApplication(_Any): pass
class QByteArray(_Any): pass
class QIcon(_Any): pass
class QInputDialog(_Any): pass
class QMessageBox(_Any): pass
class QModelIndex(_Any): pass
class QObject(_Any): pass
class QPixmap(_Any): pass
class QPushButton(_Any): pass
class QVariant(_Any): pass
