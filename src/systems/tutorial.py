from typing import List, Optional
from data_models import TutorialStep

class TutorialSystem:
    def __init__(self, steps: List[TutorialStep]):
        self.steps = steps
        self.current_index = 0
        self.visible = True

    def current_step(self) -> Optional[TutorialStep]:
        if not self.visible or self.current_index >= len(self.steps):
            return None
        return self.steps[self.current_index]

    def notify(self, event_key: str):
        step = self.current_step()
        if not step:
            return
        if event_key == step.target_event:
            step.completed = True
            self.current_index += 1
            if self.current_index >= len(self.steps):
                self.visible = False

    def skip(self):
        self.visible = False

    def reset(self):
        for step in self.steps:
            step.completed = False
        self.current_index = 0
        self.visible = True
