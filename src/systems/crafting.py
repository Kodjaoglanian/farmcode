from typing import Dict
from data_models import CraftRecipe, Resource

class CraftingSystem:
    def __init__(self, recipes: Dict[str, CraftRecipe], resources: Dict[str, Resource]):
        self.recipes = recipes
        self.resources = resources

    def tick(self, dt: float):
        for recipe in self.recipes.values():
            if recipe.active:
                recipe.progress += dt
                if recipe.progress >= recipe.time_sec:
                    # produce outputs
                    for k,v in recipe.outputs.items():
                        r = self.resources[k]
                        r.amount = min(r.capacity, r.amount + v)
                    recipe.progress = 0.0
                    recipe.active = False

    def start(self, key: str) -> bool:
        recipe = self.recipes[key]
        if recipe.active:
            return False
        # cost inputs
        if any(self.resources[k].amount < v for k,v in recipe.inputs.items()):
            return False
        for k,v in recipe.inputs.items():
            self.resources[k].amount -= v
        recipe.active = True
        recipe.progress = 0.0
        return True
