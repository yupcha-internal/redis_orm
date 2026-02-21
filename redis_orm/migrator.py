from .model import model_registry

class Migrator:
    def __init__(self):
        pass

    def run(self):
        for model_name, model in model_registry.items():
            model._update_indexes()