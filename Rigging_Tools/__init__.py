from .ui import MainGenerationPanel
from .Core import properties
from .Core import MainRigGeneration

runmodules = (
    MainGenerationPanel,
    properties,
    MainRigGeneration, 
)


def register():
    for module in runmodules:
        module.register()

def unregister():
    for module in reversed(runmodules):
        module.unregister()