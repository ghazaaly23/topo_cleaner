def classFactory(iface):
    from .plugin import TopoCleaner
    return TopoCleaner(iface)
