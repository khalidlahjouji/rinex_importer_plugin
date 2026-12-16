def classFactory(iface):
    from .rinex_importer import RinexImporterPlugin
    return RinexImporterPlugin(iface)