import json
import os
from typing import Dict
from data_models import Resource, Sector, Upgrade, CraftRecipe, Achievement, Mission, PlayerProfile

SAVE_FILE = "farm_manager_save.json"

def save_game(path: str, resources: Dict[str, Resource], sectors: Dict[str, Sector], upgrades: Dict[str, Upgrade],
              recipes: Dict[str, CraftRecipe], achievements: Dict[str, Achievement], missions: Dict[str, Mission], profile: PlayerProfile):
    data = {
        'resources': {k: vars(v) for k,v in resources.items()},
        'sectors': {k: vars(v) for k,v in sectors.items()},
        'upgrades': {k: vars(v) for k,v in upgrades.items()},
        'recipes': {k: vars(v) for k,v in recipes.items()},
        'achievements': {k: vars(v) for k,v in achievements.items()},
        'missions': {k: vars(v) for k,v in missions.items()},
        'profile': vars(profile)
    }
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_game(path: str, resources: Dict[str, Resource], sectors: Dict[str, Sector], upgrades: Dict[str, Upgrade],
              recipes: Dict[str, CraftRecipe], achievements: Dict[str, Achievement], missions: Dict[str, Mission], profile: PlayerProfile):
    if not os.path.exists(path):
        return False
    with open(path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for k,v in data['resources'].items():
        if k in resources:
            resources[k].amount = v['amount']
    for k,v in data['sectors'].items():
        if k in sectors:
            sectors[k].level = v['level']
            sectors[k].output_multiplier = v.get('output_multiplier', 1.0)
            sectors[k].event_multiplier = v.get('event_multiplier', 1.0)
            sectors[k].active = v.get('active', sectors[k].active)
            sectors[k].activation_cost = v.get('activation_cost', sectors[k].activation_cost)
    for k,v in data['upgrades'].items():
        if k in upgrades:
            upgrades[k].level = v['level']
    for k,v in data['recipes'].items():
        if k in recipes:
            recipes[k].progress = v['progress']
            recipes[k].active = v['active']
    for k,v in data['achievements'].items():
        if k in achievements:
            achievements[k].unlocked = v['unlocked']
    for k,v in data['missions'].items():
        if k in missions:
            missions[k].completed = v['completed']
            missions[k].last_reset_day = v['last_reset_day']
    prof = data.get('profile', {})
    profile.play_time_sec = prof.get('play_time_sec', profile.play_time_sec)
    profile.total_clicks = prof.get('total_clicks', profile.total_clicks)
    profile.prestige_count = prof.get('prestige_count', profile.prestige_count)
    return True
