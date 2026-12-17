from typing import Dict, List, Optional
from BaseClasses import Item, ItemClassification, Region, Tutorial, LocationProgressType, CollectionState
from Options import OptionError, Option
from rule_builder.rules import *
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, Type, components, launch as launch_component, icon_paths
from .regions import HitmanRegion
from .settings import HitmanSettings
from .items import HitmanItem, item_table, base_id
from .options import HitmanOptions
from .locations import HitmanLocation, location_table, sanity_location_table, level_completion_location_table, \
    mission_info_table, game_changers_table, \
    LocationTableEntry, item_pickup_location_table, ut_named_sections_table, split_item_pickup_location_table


class HitmanWeb(WebWorld):
    theme = "partyTime"
    tutorials = [Tutorial(
        "Multiworld Setup Guide",
        "A guide to setting up the Hitman Archipelago Multiworld",
        "English",
        "setup_en.md",
        "setup/en",
        ["BenDipp"])]
    option_groups = options.option_groups

def launch_client(*args):
    from .client import launch
    launch_component(launch, name="HitmanClient", args=args)


components.append(Component("HITMAN World of Assassination Client", "HitmanClient", func=launch_client, component_type=Type.CLIENT,icon=__name__))
icon_paths[__name__] = f"ap:{__name__}/assets/icon.png"

class HitmanWorld(World):
    """
    Hitman: World of Assassination is a stealth action game developed by IO Interactive.
    Play as Agent 47, a genetically engineered assassin, and travel the globe to eliminate high-profile targets with creativity and precision.
    """

    game = "HITMAN World of Assassination"
    web = HitmanWeb()
    settings: HitmanSettings
    options_dataclass = HitmanOptions
    options: HitmanOptions

    @staticmethod
    def map_page_index(map_name):
        if map_name not in list(mission_info_table):
            return 0
        #UniversalTracker only uses this function once in load_map.
        #Though this function is supposed to return an id as int, the result is saved
        #to the same variable as is used for str map names, which are evaluated and converted to
        #int ids right below this function call. Only problem is the line:
        #if not self.auto_tab or map_id < 0 or map_id >= len(self.maps):
        #To not trigger a "< not supported between str and int", we sneak the str past
        #these checks.
        class HiddenString(str):
            def __lt__(self, other):
                return False

            def __ge__(self, other):
                return False

            def __eq__(self, other):
                return str(self) == other

        return HiddenString(mission_info_table[map_name].name)

    tracker_world: ClassVar = {
        "map_page_folder" : "tracker",
        "map_page_maps" : "maps/maps.json",
        "map_page_locations" : ["locations/itempickup_map_locations.json",
                                "locations/itempickup_overview_locations.json",
                                "locations/itempickup_map_non_master_locations.json",
                                "locations/completion_locations.json",
                                "locations/elimination_locations.json",
                                "locations/disguise_locations.json"],
        "map_page_layouts": ["layouts/layout.json"],
        "map_page_setting_key" : "{player}_{team}_UT_MAP",
        "map_page_index": map_page_index
    }

    location_name_to_id = {name: data.id + base_id for name, data in location_table.items()}
    item_name_to_id = {name: data.id + base_id for name, data in item_table.items()}

    #Keep as list with playerId to differentiate enttilements from multiple players using same world
    enabled_entitlements:Dict[int,list] = {}

    @staticmethod
    def build_name_groups(item_list):
        name_groups = {}
        for name, data in item_list.items():
            groups = data.item_groups
            if not groups:  # skip if empty
                continue
            for group in groups:
                name_groups.setdefault(group, set()).add(name)
        return name_groups

    @staticmethod
    def build_location_groups(location_list):
        name_groups = {}
        for name, data in location_list.items():
            groups = data.location_groups
            if not groups:  # skip if empty
                continue
            for group in groups:
                name_groups.setdefault(group, set()).add(name)
        return name_groups

    location_name_groups = build_location_groups(location_table)
    item_name_groups = build_name_groups(item_table)
    
    # Universal Tracker support:
    @staticmethod
    def interpret_slot_data(slot_data: Dict[str, Any]) -> Dict[str, Any]:
        return slot_data
    ut_can_gen_without_yaml = True

    def generate_early(self):
        enabled_missions = list(
            self.options.included_s1_missions.value |
            self.options.included_s2_missions.value |
            self.options.included_s2_dlc_missions.value |
            self.options.included_s3_missions.value |
            self.options.included_patient_zero_missions.value |
            self.options.included_bonus_missions.value |
            self.options.included_sniper_missions.value)
        enabled_missions.sort()

        if self.options.starting_mission.current_key not in enabled_missions\
          and self.options.starting_mission.value != self.options.starting_mission.option_random_mission:
            raise OptionError("Cannot set "+self.options.starting_mission.current_key+" as starting Mission when it is not enabled.")

        if (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
          or self.options.goal_mode.value == self.options.goal_mode.option_mission_completion) \
          and self.options.goal_mission.value != self.options.goal_mission.option_random_mission\
          and self.options.starting_mission.current_key not in enabled_missions:
            raise OptionError("Cannot set "+self.options.goal_mission.current_key+" as goal Mission when it is not enabled.")

        if self.options.starting_mission.value == self.options.starting_mission.option_random_mission:
            if (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
            or self.options.goal_mode.value == self.options.goal_mode.option_mission_completion) \
            and self.options.goal_mission.value != self.options.goal_mission.option_random_mission:
                enabled_missions.remove(self.options.goal_mission.current_key)

            setattr(self.options, "starting_mission", self.options.starting_mission.from_text(self.random.choice(enabled_missions)))

        if self.options.goal_mission.value == self.options.goal_mission.option_random_mission:
            enabled_missions.remove(self.options.starting_mission.current_key)
            setattr(self.options, "goal_mission", self.options.goal_mission.from_text(self.random.choice(enabled_missions)))

        if self.options.game_version.value < 3 and len(self.options.included_s3_missions.value) != 0:
            raise OptionError("Cannot enable HITMAN 3 Missions when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        if self.options.game_version.value < 2 and len(self.options.included_s2_missions.value) != 0:
            raise OptionError("Cannot enable HITMAN 2 Missions when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        if self.options.game_version.value < 2 and len(self.options.included_sniper_missions.value) != 0:
            raise OptionError("Cannot enable Sniper Assassin Missions when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        for mission in self.options.included_bonus_missions.value:
            if self.options.game_version.value not in mission_info_table[mission].available_in_games:
                raise OptionError("Cannot enable Bonus Mission "+mission+" when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        if self.options.game_version.value not in mission_info_table[self.options.starting_mission.current_key].available_in_games:
            raise OptionError("Cannot set "+self.options.starting_mission.current_key+" as starting Mission when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        if (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
        or self.options.goal_mode.value == self.options.goal_mode.option_mission_completion) \
        and self.options.game_version.value not in mission_info_table[self.options.goal_mission.current_key].available_in_games:
            raise OptionError("Cannot set "+self.options.goal_mission.current_key+" as goal Mission when HITMAN "+str(self.options.game_version.value)+" is selected as game")

        if self.options.random_targets.value and self.options.min_number_of_targets.value > self.options.max_number_of_targets.value:
            print("WARNING "+self.player_name+": Minimum number of targets cannot exceed Maximum number of targets, Swapping values to avoid generation Failure.")
            min = self.options.min_number_of_targets.value
            self.options.min_number_of_targets.value = self.options.max_number_of_targets.value
            self.options.max_number_of_targets.value = min

        if self.options.random_complications.value and self.options.min_number_of_complications.value > self.options.max_number_of_complications.value:
            print("WARNING "+self.player_name+": Minimum number of complications cannot exceed Maximum number of complications, Swapping values to avoid generation Failure.")
            min = self.options.min_number_of_complications.value
            self.options.min_number_of_complications.value = self.options.max_number_of_complications.value
            self.options.max_number_of_complications.value = min

        if (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion or
        self.options.goal_mode.value == self.options.goal_mode.option_mission_completion) and\
        self.options.goal_mission.value == self.options.starting_mission.value:
            raise OptionError("Goal Mission cannot be the same as Starting Level")

        if any(x.startswith("Mission - ") for x in self.options.excluded_items.value) or\
           any(x.startswith("Mission - ") for x in self.options.excluded_starting_items.value):
            raise OptionError("Cannot exclude Mission-Items. If you want to exclude a Mission, use the \"included_x_missions\" options.")

        if any(x.startswith("Destination - ") for x in self.options.excluded_items.value) or\
           any(x.startswith("Destination - ") for x in self.options.excluded_starting_items.value):
            raise OptionError("Cannot exclude Destination-Items. If you want to exclude a Destination, use the \"included_x_missions\" options.")

        if self.options.include_sniper_assassin_weapons.value and self.options.game_version.value != 3:
            raise OptionError("Sniper Assassin Weapons can only be enabled when game version is HITMAN 3")

        if self.options.include_sniper_suits.value and self.options.game_version.value == 1:
            raise OptionError("Sniper Assassin Suits can only be enabled when game version is HITMAN 3 or HITMAN 2")

        if self.options.trap_percentage.value != 0 and self.options.game_version.value != self.options.game_version.option_hitman_world_of_assassination:
            raise OptionError("Traps can only be enabled when game version is HITMAN 3")

        if self.options.trap_percentage.value != 0 and all(w==0 for _,w in self.options.trap_weights.value.items()):
            raise OptionError("At least one trap needs to have a non-zero weight if traps are enabled.")

        self.enabled_entitlements[self.player] = []

        # Universal Tracker support:
        if hasattr(self.multiworld, "generation_is_fake"):
            if hasattr(self.multiworld, "re_gen_passthrough"):
                if self.game in self.multiworld.re_gen_passthrough:
                    slot_data = self.multiworld.re_gen_passthrough[self.game]
                    for key, value in slot_data.items():
                        opt: Optional[Option] = getattr(self.options, key, None)
                        if opt is not None:
                            # You can also set .value directly but that won't work if you have OptionSets
                            try:
                                setattr(self.options, key, opt.from_any(value))
                            except Exception as e:
                                print("Exception '"+str(e)+"' in HitmanWorld.generate_early")
                    self.enabled_entitlements[self.player] = slot_data["entitlements"]
                    self.goal_location = self.location_id_to_name[slot_data["goal_location_id"]]
                    return
        
        # make sure the goal Level is added as location
        if self.options.goal_mode.value == self.options.goal_mode.option_mission_completion or \
        self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion:
            self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key)
            match self.options.goal_rating.value:
                case self.options.goal_rating.option_any:
                                self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key + "_completed")
                                self.goal_location = mission_info_table[self.options.goal_mission.current_key].name + " Completed"
                case self.options.goal_rating.option_silent_assassin:
                                self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key + "_sa")
                                self.goal_location = mission_info_table[self.options.goal_mission.current_key].name + " Completed - Silent Assassin"
                case self.options.goal_rating.option_suit_only:
                                self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key + "_so")
                                self.goal_location = mission_info_table[self.options.goal_mission.current_key].name + " Completed - Suit Only"
                case self.options.goal_rating.option_silent_assassin_suit_only:
                                self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key + "_saso")
                                self.goal_location = mission_info_table[self.options.goal_mission.current_key].name + " Completed - Silent Assassin, Suit Only"
                case self.options.goal_rating.option_sniper_assassin:
                                self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key + "_sna")
                                self.goal_location = mission_info_table[self.options.goal_mission.current_key].name + " Completed - Sniper Assassin"

        self.enabled_entitlements[self.player].extend(self.options.included_s1_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_s2_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_s2_dlc_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_s3_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_patient_zero_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_bonus_missions.value)
        self.enabled_entitlements[self.player].extend(self.options.included_sniper_missions.value)

        if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions and\
           self.options.goal_amount.value > len(set(self.enabled_entitlements[self.player])):
            raise OptionError("Not enough Missions enabled for chosen Goal Amount.")

        if (self.options.goal_mode.value == self.options.goal_mode.option_mission_completion or
           self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion) and\
           self.options.goal_rating.value == self.options.goal_rating.option_sniper_assassin and\
           self.options.goal_mission.value == self.options.goal_mission.option_untouchable:
            raise OptionError("Untouchable Completed - Sniper Assassin cannot be set as goal, since Untouchable cannot be completed with a Sniper Assassin rating.")

        if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions and\
           self.options.goal_rating == self.options.goal_rating.option_sniper_assassin and\
           "untouchable" in self.enabled_entitlements[self.player] and\
           self.options.goal_amount.value > len(set(self.enabled_entitlements[self.player]))-1:
            raise OptionError("Not enough Missions enabled for chosen Goal Amount. (Note: Untouchable cannot contain a Sniper Assassin check)")

        if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions:
            match self.options.goal_rating.value:
                case self.options.goal_rating.option_any:
                    self.options.missions_with_check_for_completion.value.add("all")
                case self.options.goal_rating.option_silent_assassin:
                    self.options.missions_with_check_for_sa.value.add("all")
                case self.options.goal_rating.option_suit_only:
                    self.options.missions_with_check_for_so.value.add("all")
                case self.options.goal_rating.option_silent_assassin_suit_only:
                    self.options.missions_with_check_for_saso.value.add("all")
                case self.options.goal_rating.option_sniper_assassin:
                    self.options.missions_with_check_for_sna.value.add("all")

        # enable completion checks
        if "all" in self.options.missions_with_check_for_completion.value:
            self.enabled_entitlements[self.player].append("completed")
        else:
            for mission in self.options.missions_with_check_for_completion.value:
                self.enabled_entitlements[self.player].append(mission+"_completed")

        if "all" in self.options.missions_with_check_for_sa.value:
            self.enabled_entitlements[self.player].append("sa")
        else:
            for mission in self.options.missions_with_check_for_sa.value:
                self.enabled_entitlements[self.player].append(mission+"_sa")

        if "all" in self.options.missions_with_check_for_so.value:
            self.enabled_entitlements[self.player].append("so")
        else:
            for mission in self.options.missions_with_check_for_so.value:
                self.enabled_entitlements[self.player].append(mission+"_so")

        if "all" in self.options.missions_with_check_for_saso.value:
            self.enabled_entitlements[self.player].append("saso")
        else:
            for mission in self.options.missions_with_check_for_saso.value:
                self.enabled_entitlements[self.player].append(mission+"_saso")

        if "all" in self.options.missions_with_check_for_sna.value:
            self.enabled_entitlements[self.player].append("sna")
        else:
            for mission in self.options.missions_with_check_for_sna.value:
                self.enabled_entitlements[self.player].append(mission+"_sna")

        if self.options.enable_itemsanity:
            if self.options.split_itemsanity:
                self.enabled_entitlements[self.player].append("split_itemsanity")
            else:
                self.enabled_entitlements[self.player].append("itemsanity")
        
        if self.options.enable_disguisesanity:
            self.enabled_entitlements[self.player].append("disguisesanity")

        if self.options.item_packages.value == self.options.item_packages.option_in_itempool:
            self.enabled_entitlements[self.player].append("packages_in_pool")
        
        if self.options.include_sniper_assassin_weapons:
            self.enabled_entitlements[self.player].append("heavy_snipers")

        if self.options.include_sniper_suits:
            self.enabled_entitlements[self.player].append("sniper_suits")

        if self.options.game_difficulty.value == self.options.game_difficulty.option_master:
            self.enabled_entitlements[self.player].append("master")

        #Check for version specific DLC
        match self.options.game_version.value:
            case self.options.game_version.option_hitman_world_of_assassination:
                self.enabled_entitlements[self.player].append("H3_BASE")
                
                if self.options.include_freelancer_items:
                    self.enabled_entitlements[self.player].append("H3_FREELANCER") 

                if self.options.include_deluxe_items:
                    self.enabled_entitlements[self.player].append("H3_DELUXE_PACK")

                if self.options.include_h2_expansion_items:
                    self.enabled_entitlements[self.player].append("H3_H2_EXPANSION")

                if self.options.include_sins_items: #TODO: options for individual enable
                    self.enabled_entitlements[self.player].append("H3_SINS_GREED")
                    self.enabled_entitlements[self.player].append("H3_SINS_PRIDE")
                    self.enabled_entitlements[self.player].append("H3_SINS_SLOTH")
                    self.enabled_entitlements[self.player].append("H3_SINS_LUST")
                    self.enabled_entitlements[self.player].append("H3_SINS_GLUTTONY")
                    self.enabled_entitlements[self.player].append("H3_SINS_ENVY")
                    self.enabled_entitlements[self.player].append("H3_SINS_WRATH")

                if self.options.include_trinity_items:
                    self.enabled_entitlements[self.player].append("H3_TRINITY")

                if self.options.include_street_art_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_CONCRETEART")

                if self.options.include_makeshift_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_MAKESHIFTSCRAP")

                if self.options.include_sports_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_SPORT")
                    self.enabled_entitlements[self.player].append("H3_ET_PENICILLIN_ITEMS")

                if self.options.include_getaway_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_EG04")

                if self.options.include_alterego_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_EG05")

                if self.options.include_rockstar_items:
                    self.enabled_entitlements[self.player].append("H3_VANITY_EG06")
                # Check for H3 Elusive Target DLCs
                if self.options.include_splitter_items:
                    self.enabled_entitlements[self.player].append("H3_ET_LAMBIC")

                if self.options.include_disruptor_items:
                    self.enabled_entitlements[self.player].append("H3_ET_PENICILLIN")
                    self.enabled_entitlements[self.player].append("H3_ET_PENICILLIN_ITEMS")

                if self.options.include_undying_items:
                    self.enabled_entitlements[self.player].append("H3_ET_SAMBUCA")

                if self.options.include_drop_items:
                    self.enabled_entitlements[self.player].append("H3_ET_TOMORROWLAND")

                if self.options.include_banker_items:
                    self.enabled_entitlements[self.player].append("H3_ET_FRENCHMARTINI")

                if self.options.include_bruce_lee_items:
                    self.enabled_entitlements[self.player].append("H3_ET_BAIJU")

                if self.options.include_eminem_items:
                    self.enabled_entitlements[self.player].append("H3_ET_BELLINI")

                if self.options.include_jovovich_items:
                    self.enabled_entitlements[self.player].append("H3_ET_FILUR")

                if self.options.include_wizard_items:
                    self.enabled_entitlements[self.player].append("H3_ET_POMADA")

                if self.options.include_herbalist_items:
                    self.enabled_entitlements[self.player].append("H3_ET_GREENTINI")

                if self.options.include_shamrock_items:
                    self.enabled_entitlements[self.player].append("H3_ET_SHAMROCK")

            case self.options.game_version.option_hitman_2:
                self.enabled_entitlements[self.player].append("H2_BASE")

                if self.options.include_h2_legacy_items:
                    self.enabled_entitlements[self.player].append("H2_LEGACY")

                if self.options.include_h2_silver_items \
                or self.options.include_h2_gold_items:
                    self.enabled_entitlements[self.player].append("H2_EXECUTIVE")
                    self.enabled_entitlements[self.player].append("H2_COLLECTORS_OR_EXECUTIVE")
                    self.enabled_entitlements[self.player].append("H2_WINTER_SPORTS")
                    self.enabled_entitlements[self.player].append("H2_GREEDY")

                if self.options.include_h2_gold_items:
                    self.enabled_entitlements[self.player].append("H2_COLLECTORS")
                    self.enabled_entitlements[self.player].append("H2_COLLECTORS_OR_EXECUTIVE")
                    self.enabled_entitlements[self.player].append("H2_SMART_CASUAL")
                    self.enabled_entitlements[self.player].append("H2_STINGRAY")

            # Check for H1 DLC
            case self.options.game_version.option_hitman_1:
                self.enabled_entitlements[self.player].append("H1_BASE")

                if self.options.include_h1goty_items:
                    self.enabled_entitlements[self.player].append("H1_GOTY")

                if self.options.include_requiempack_items:
                    self.enabled_entitlements[self.player].append("H1_REQUIEM_PACK")

        self.enabled_entitlements[self.player] = sorted(self.enabled_entitlements[self.player]) #Fix OptionSets giving non-deterministic order for same seed and yaml

        if self.options.random_targets.value:
            target_slot_data = ""
            already_used_targets = []
            for mission in mission_info_table:
                if mission in self.enabled_entitlements[self.player]:
                    num_of_targets = self.random.randint(self.options.min_number_of_targets.value,self.options.max_number_of_targets.value)
                    valid_targets = mission_info_table[mission].valid_targets.copy()
                    if self.options.game_difficulty.value != self.options.game_difficulty.option_master:
                        valid_targets += mission_info_table[mission].valid_targets_non_master
                    for target in self.options.disallowed_random_targets.value:
                        if location_table["Elimination - "+target].id in valid_targets:
                            valid_targets.remove(location_table["Elimination - "+target].id)
                    if len(valid_targets) == 0 and self.options.enable_target_checks.value:
                        for i in mission_info_table[mission].vanilla_targets:
                            self.enabled_entitlements[self.player].append("TARGET_"+str(i))
                    for i in range(0, num_of_targets):
                        if len(valid_targets) <= len(already_used_targets):
                            break
                        chosen_target = self.random.choice(list(target for target in valid_targets if target not in already_used_targets))
                        target_slot_data += str(chosen_target)+"_"
                        already_used_targets.append(chosen_target)

                        if self.options.enable_target_checks.value:
                            self.enabled_entitlements[self.player].append("TARGET_"+str(chosen_target))

                target_slot_data+="-"
                already_used_targets = []

            self.target_slotdata = target_slot_data
        else:
            self.enabled_entitlements[self.player].append("vanilla_targets")
            if self.options.enable_target_checks.value:
                for mission in mission_info_table:
                    if mission in self.enabled_entitlements[self.player]:
                        for i in mission_info_table[mission].vanilla_targets:
                            self.enabled_entitlements[self.player].append("TARGET_"+str(i)) #TODO: could be replaced with "vanilla_targets" entitlement

            self.target_slotdata = "vanilla"

        if self.options.random_complications.value:
            complication_slot_data = ""
            complication_weights = self.options.complications_weights.value
            num_of_missions = sum(1 for mission in mission_info_table if mission in self.enabled_entitlements[self.player] and not mission == "untouchable") #TODO: generic for Vector and others

            for mission in mission_info_table:
                if mission in self.enabled_entitlements[self.player] and mission != "untouchable":
                    num_of_complications = self.random.randint(self.options.min_number_of_complications.value,
                                                               self.options.max_number_of_complications.value)

                    already_used_complications = []
                    available_complications = complication_weights.copy()

                    if mission == "top_of_world" and self.options.starting_mission.value == self.options.starting_mission.option_top_of_world:
                        #if dubai is starting location, there is no chance to gain other Starting Location to avoid softlock
                        available_complications["No Agility"] = 0

                    if mission == "end_of_era" and self.options.starting_mission.value == self.options.starting_mission.option_end_of_era and\
                       not self.options.random_targets.value and not self.options.enable_target_checks.value and not self.options.enable_itemsanity and\
                       not self.options.enable_disguisesanity.value:
                        #if chongqing is starting location, has vanilla targets and there are only completion checks,
                        #there is no chance to gain other Starting Location to avoid softlock (one that skips reactor)
                        available_complications["No Agility"] = 0

                    if mission == self.options.goal_mission.current_key\
                       and self.options.goal_rating.value == self.options.goal_rating.option_sniper_assassin\
                       and (self.options.goal_mode.value == self.options.goal_mode.option_mission_completion
                       or  self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion):
                        #if goal_level is relevant and goal_rating is sna
                        #remove no ballistic to ensure the goal_check is not removed
                        available_complications["No Balistic Kills"] = 0
                        available_complications["Accident Kills Only"] = 0

                    if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions\
                       and self.options.goal_rating.value == self.options.goal_rating.option_sniper_assassin:
                        #if goal_mode is level_completion and goal_rating is sna and there are already too many no_ballistics
                        #make sure remaining levels don't have no_ballistic so that there are enough contract pieces
                        if num_of_missions - complication_slot_data.count(str(game_changers_table["No Balistic Kills"][0])) \
                           - complication_slot_data.count(str(game_changers_table["Accident Kills Only"][0])) <= self.options.goal_amount.value:
                            available_complications["No Balistic Kills"] = 0
                            available_complications["Accident Kills Only"] = 0

                    if mission == "last_yardbird" or mission == "pen_and_sword" or mission == "crime_and_punishment" or mission == "vector":
                        #never allow "no ballistics" on Sniper only missions
                        #also not "Accidents only" but maybe that's just me
                        available_complications["No Balistic Kills"] = 0
                        available_complications["Accident Kills Only"] = 0

                    if mission == "situs inversus" and not self.options.random_targets.value:
                        #since Soders still triggers "CrowdNPC_Died", we cannot allow "no non-target kills"
                        #while killing only his heart would still work, forcing it is not very user friendy.
                        available_complications["No Civilian Casualties"] = 0
                        available_complications["No Non-Target Civilian Kills or Pacifications"] = 0

                    for _ in range(0, num_of_complications):
                        if 0 == sum(1 for x, w in available_complications.items() if w != 0 and x not in already_used_complications):
                            break
                        chosen_complication = self.random.choice(
                            [x for x, w in available_complications.items()
                             for _ in range(w)
                             if w != 0 and x not in already_used_complications]
                        )

                        already_used_complications.append(chosen_complication)
                        for entitlement in game_changers_table[chosen_complication][1]:
                            self.enabled_entitlements[self.player].append(mission+entitlement)

                        complication_slot_data += str(game_changers_table[chosen_complication][0]) + "_"

                complication_slot_data += "-"
            self.complications = complication_slot_data
        else:
            self.complications = "vanilla"

        if "end_of_era_no_agility" in self.enabled_entitlements[self.player]\
        and "vanilla_targets" in self.enabled_entitlements[self.player]:
            self.enabled_entitlements[self.player].append("end_of_era_need_to_skip_datacore")

        if self.options.disable_annoying_locations.value.get("skip_locations_with_wait_time", 0):
            self.enabled_entitlements[self.player].append("SKIP_LOCATIONS_WITH_WAIT_TIMES")
        if self.options.disable_annoying_locations.value.get("skip_locations_with_extra_steps", 0):
            self.enabled_entitlements[self.player].append("SKIP_LOCATIONS_WITH_EXTRA_STEPS")
        if self.options.disable_annoying_locations.value.get("skip_locations_carried_by_npcs", 0):
            self.enabled_entitlements[self.player].append("SKIP_LOCATIONS_FROM_CARRIED_ITEMS")
        if self.options.disable_annoying_locations.value.get("skip_locations_requiring_other_items", 0):
            self.enabled_entitlements[self.player].append("SKIP_LOCATIONS_THAT_REQUIRE_OTHER_ITEM")
        if self.options.disable_annoying_locations.value.get("skip_buried_locations", 0):
            self.enabled_entitlements[self.player].append("SKIP_BURIED_LOCATIONS")

    def create_regions(self) -> None:
        menu_region = Region("Menu", self.player, self.multiworld)
        self.multiworld.regions.append(menu_region)

        map_region = Region("Non Menu Region", self.player, self.multiworld)
        self.multiworld.regions.append(map_region)
        menu_region.connect(map_region)

        if self.options.remove_goal_mission_locations.value == self.options.remove_goal_mission_locations.option_remove\
         and (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
         or  self.options.goal_mode.value == self.options.goal_mode.option_mission_completion):
            while self.options.goal_mission.current_key in self.enabled_entitlements[self.player]:
                self.enabled_entitlements[self.player].remove(self.options.goal_mission.current_key)

        if self.options.max_sanity_checks_per_mission.value > 0:
            if hasattr(self.multiworld, "re_gen_passthrough"):
                allowed_sanity_checks = self.multiworld.re_gen_passthrough[self.game]["allowed_sanity_checks"]
            else:
                max_per_level = self.options.max_sanity_checks_per_mission.value

                # Build mapping: check -> set(levels it belongs to)
                check_levels = {}
                for check in sanity_location_table:
                    if not sanity_location_table[check].is_allowed(self.enabled_entitlements[self.player]):
                        continue
                    levels = set()

                    for mission in mission_info_table:
                        if any(condition.is_fulfilled(self.enabled_entitlements[self.player]) and
                          "Mission - "+mission_info_table[mission].name in condition.required_items
                          for condition in sanity_location_table[check].inclusion_conditions):
                            levels.add(mission)

                    if levels:
                        check_levels[check] = levels

                # Track how many checks each level currently has
                level_counts = {level: 0 for level in mission_info_table}
                allowed_sanity_checks = []

                # Shuffle checks to keep randomness
                all_checks = list(check_levels.keys())
                self.random.shuffle(all_checks)

                for check in all_checks:
                    levels = check_levels[check]

                    # Only allow if ALL levels are still below cap
                    if all(level_counts[level] < max_per_level for level in levels):
                        allowed_sanity_checks.append(check)
                        for mission in levels:
                            level_counts[mission] += 1

                self.allowed_sanity_checks = allowed_sanity_checks
        else:
            allowed_sanity_checks = list(sanity_location_table.keys())

        for location in location_table:
            
            if location in sanity_location_table and location not in allowed_sanity_checks:
                continue

            if location_table[location].is_allowed(self.enabled_entitlements[self.player]):
                map_region.add_locations({location :self.location_name_to_id[location]},HitmanLocation)
                self.set_rule(self.multiworld.get_location(location, self.player), location_table[location].get_rule(self.enabled_entitlements[self.player]))

        if self.options.goal_mode.value == self.options.goal_mode.option_contract_collection or \
        self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion:
            map_region.add_locations({"All Contract Pieces Collected":self.location_name_to_id["All Contract Pieces Collected"]},HitmanLocation)
            self.set_rule(self.multiworld.get_location("All Contract Pieces Collected", self.player),
                          Has("Contract Piece",self.options.goal_required_contract_pieces.value))

        if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions:
            map_region.add_locations({"All Contract Pieces Collected":self.location_name_to_id["All Contract Pieces Collected"]},HitmanLocation)
            self.set_rule(self.multiworld.get_location("All Contract Pieces Collected", self.player),
                          Has("Contract Piece",self.options.goal_amount.value))

        if self.options.remove_goal_mission_locations.value == self.options.remove_goal_mission_locations.option_exclude\
         and (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
         or  self.options.goal_mode.value == self.options.goal_mode.option_mission_completion):

            goal_item = "Mission - "+mission_info_table[self.options.goal_mission.current_key].name
            for location in map_region.locations:
                if not any(item.startswith("Mission - ") and item != goal_item for x in location_table[location.name].fulfilled_conditions(self.enabled_entitlements[self.player]) for item in x.required_items):
                    location.progress_type = LocationProgressType.EXCLUDED

        #Re-add goal location if it wasn't added because of remove_goal_level_locations
        if self.options.remove_goal_mission_locations.value == self.options.remove_goal_mission_locations.option_remove\
         and (self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion
         or  self.options.goal_mode.value == self.options.goal_mode.option_mission_completion):
            self.enabled_entitlements[self.player].append(self.options.goal_mission.current_key)
            if not any(location.name == self.goal_location for location in map_region.locations):
                map_region.add_locations({self.goal_location:self.location_name_to_id[self.goal_location]},HitmanLocation)
                self.set_rule(self.multiworld.get_location(self.goal_location, self.player), location_table[self.goal_location].get_rule(self.enabled_entitlements[self.player]))
                self.multiworld.get_location(self.goal_location, self.player).progress_type = LocationProgressType.EXCLUDED

        if hasattr(self.multiworld, "generation_is_fake") and self.options.enable_itemsanity.value:
            if not self.options.split_itemsanity.value:
                self.enabled_entitlements[self.player].append("split_itemsanity") #To be able to use the access_rules of the split_itemsanity versions
                for mission in mission_info_table:
                    if not mission in self.enabled_entitlements[self.player]:
                        continue

                    for location in map_region.locations:
                        if location.name in item_pickup_location_table and\
                        "Mission - "+mission_info_table[mission].name in location_table[location.name].get_required_items(self.enabled_entitlements[self.player]):
                            new_name = location.name+("​" * mission_info_table[mission].index)
                            self.create_ut_event(new_name,location.name,location_table[location.name.replace("-","- "+mission_info_table[mission].name+" -",1)].get_rule(self.enabled_entitlements[self.player]),menu_region)
            for section_tuple in ut_named_sections_table:
                for location in frozenset(self.get_locations()):
                    if location.name in section_tuple[1]:
                        if self.options.split_itemsanity.value:
                            self.create_ut_event(section_tuple[0], section_tuple[1][0], split_item_pickup_location_table[section_tuple[1][0]].get_rule(self.enabled_entitlements[self.player]), map_region)
                            self.create_ut_event(section_tuple[1][0]+("​"*section_tuple[1][1].count("​")), section_tuple[1][0], split_item_pickup_location_table[section_tuple[1][0]].get_rule(self.enabled_entitlements[self.player]), map_region)
                        else:
                            self.create_ut_event(section_tuple[0], section_tuple[1][1].strip("​"), split_item_pickup_location_table[section_tuple[1][0]].get_rule(self.enabled_entitlements[self.player]), map_region)
            if not self.options.split_itemsanity.value and "split_itemsanity" in self.enabled_entitlements[self.player]:
                self.enabled_entitlements[self.player].remove("split_itemsanity")

    def create_item(self, item:str) -> HitmanItem:
        return HitmanItem(item,item_table[item].classification,item_table[item].id+base_id,self.player)

    def create_item_with_classification(self, item:str, itemtype:ItemClassification) -> HitmanItem:
        return HitmanItem(item,itemtype,item_table[item].id+base_id,self.player)

    def create_event(self, event: str) -> HitmanItem:
        return HitmanItem(event, ItemClassification.progression, None, self.player)

    def create_ut_event(self, name:str, real_location:str, rule:Rule, connecting_region:Region):
        if any(name == location.name for location in self.multiworld.get_locations(self.player)):
            return
        region = HitmanRegion(name, self.player, self.multiworld)
        region.ut_mirrored_location = real_location #return true in "can_reach" if this location was checked
        connecting_region.connect(region, rule=rule)
        region.add_event(name, "Unused", True_(), HitmanLocation)
        self.multiworld.get_location(name,self.player).ut_mirrored_location = real_location

    def get_filler_item_name(self):
        return "Distraction - Coin"

    def create_items(self) -> None:
        item_pool : List[Item] = []

        valid_filler = []
        valid_useful = []
        priority_filler = []
        valid_duplicats = []
        starting_locations = []
        required_itemgroups = list(group for location in location_table for group in location_table[location].get_required_item_groups(self.enabled_entitlements[self.player]))
        required_items = list(item for location in location_table for item in location_table[location].get_required_items(self.enabled_entitlements[self.player]))

        match self.options.required_mission_items.value:
            case self.options.required_mission_items.option_only_mission:
                starting_locations = ["Mission - "+mission_info_table[self.options.starting_mission.current_key].name]
            case self.options.required_mission_items.option_only_destination:
                starting_locations = ["Destination - "+mission_info_table[self.options.starting_mission.current_key].destination]
            case self.options.required_mission_items.option_both_mission_and_destination:
                starting_locations = ["Mission - " + mission_info_table[self.options.starting_mission.current_key].name,
                                      "Destination - " + mission_info_table[self.options.starting_mission.current_key].destination]

        for item in item_table:
            if item_table[item].is_allowed(self.enabled_entitlements[self.player]):
                if item in self.options.excluded_starting_items.value:
                    if any(itemgroup in item_table[item].item_groups for itemgroup in required_itemgroups) or\
                        item in required_items:
                        self.multiworld.push_precollected(self.create_item_with_classification(item, ItemClassification.progression))
                    else:
                        self.multiworld.push_precollected(self.create_item(item))
                    continue
                if item in self.options.excluded_items.value:
                    continue
                if item in required_items and item not in starting_locations:
                    if item.startswith("Destination - ") and self.options.required_mission_items.value == self.options.required_mission_items.option_only_mission:
                        self.multiworld.push_precollected(self.create_item(item))
                    elif item.startswith("Mission - ") and self.options.required_mission_items.value == self.options.required_mission_items.option_only_destination:
                        self.multiworld.push_precollected(self.create_item(item))
                    else:
                        item_pool.append(self.create_item_with_classification(item, ItemClassification.progression))
                if item_table[item].classification == ItemClassification.filler and item not in self.options.prioritized_filler.value and item not in required_items:
                    valid_filler.append(item)
                if item_table[item].classification == ItemClassification.useful and item not in self.options.prioritized_filler.value and item not in required_items:
                    valid_useful.append(item)
                if item_table[item].duplicatable: #is allowed to be duplicated
                    valid_duplicats.append(item)
                if item in self.options.prioritized_filler.value and item_table[item].classification != ItemClassification.progression:
                    priority_filler.append(item)

        for itemgroup in required_itemgroups:
            if not any(itemgroup in item_table[item.name].item_groups for item in item_pool+self.multiworld.precollected_items[self.player]): #nothing from required itemgroup is included yet
                priority_filler_in_group = list(item for item in priority_filler if itemgroup in item_table[item].item_groups)
                if len(priority_filler_in_group) != 0:
                    chosen_item = self.random.choice(priority_filler_in_group)
                    priority_filler.remove(chosen_item)
                    item_pool.append(self.create_item_with_classification(chosen_item, ItemClassification.progression))
                    continue

                valid_items_in_group = list(item for item in (valid_filler+valid_useful) if itemgroup in item_table[item].item_groups)
                if len(valid_items_in_group) == 0:
                    raise OptionError("Every item in itemgroup \""+itemgroup+"\" was excluded or disabled, but was required for one or more locations to be accessible.")
                chosen_item = self.random.choice(valid_items_in_group)
                if chosen_item in valid_filler:
                    valid_filler.remove(chosen_item)
                if chosen_item in valid_useful:
                    valid_useful.remove(chosen_item)
                item_pool.append(self.create_item_with_classification(chosen_item, ItemClassification.progression))

        if self.options.goal_mode.value == self.options.goal_mode.option_contract_collection or \
        self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion:
            for i in range(0, self.options.goal_required_contract_pieces.value+self.options.goal_additional_contract_pieces.value):
                item_pool.append(self.create_item_with_classification("Contract Piece", ItemClassification.progression_deprioritized_skip_balancing))

        if self.options.goal_mode.value == self.options.goal_mode.option_contract_collection_mission_completion:
            if self.options.required_mission_items.value == self.options.required_mission_items.option_only_destination:
                mission_item = "Destination - "+mission_info_table[self.options.goal_mission.current_key].destination
            else:
                mission_item = "Mission - "+mission_info_table[self.options.goal_mission.current_key].name

            if self.create_item(mission_item) in item_pool:
                item_pool.remove(self.create_item(mission_item))
            self.multiworld.get_location("All Contract Pieces Collected", self.player).place_locked_item(self.create_item(mission_item))

        if self.options.goal_mode.value == self.options.goal_mode.option_number_of_completions:
            goal_entitlement = None 
            match self.options.goal_rating.value:
                case self.options.goal_rating.option_any: goal_entitlement = "completed"
                case self.options.goal_rating.option_silent_assassin: goal_entitlement = "sa"
                case self.options.goal_rating.option_suit_only: goal_entitlement = "so"
                case self.options.goal_rating.option_silent_assassin_suit_only: goal_entitlement = "saso"
                case self.options.goal_rating.option_sniper_assassin: goal_entitlement = "sna"

            for check in level_completion_location_table:
                if level_completion_location_table[check].is_allowed(self.enabled_entitlements[self.player]) and\
                any(goal_entitlement in condition.require_any for condition in level_completion_location_table[check].inclusion_conditions):
                    self.get_location(check).place_locked_item(self.create_item("Contract Piece"))

        total_locations = len(self.multiworld.get_unfilled_locations(self.player))
        total_excluded_locations = sum(1 for x in self.multiworld.get_unfilled_locations(self.player) if x.progress_type == LocationProgressType.EXCLUDED)
        total_items = len(item_pool)

        total_filler =  total_locations - total_items
        total_traps = total_filler * self.options.trap_percentage.value/100

        if len(item_pool) > (total_locations-total_excluded_locations):
            raise OptionError("Not enough locations for progression items. Consider adding more locations or remove some Contract Pieces.")

        #fill excludeds first, to make sure not everything get promoted to deprioritized_progression and excluded locations go empty
        valid_true_filler = list(item for item in valid_filler if not any(group in item_table[item].item_groups for group in required_itemgroups))
        priority_true_filler = list(item for item in priority_filler if not any(group in item_table[item].item_groups for group in required_itemgroups))
        valid_filler_duplicates = list(item for item in valid_duplicats if not any(group in item_table[item].item_groups for group in required_itemgroups))
        for _ in range(total_excluded_locations):
            if total_traps > 0:
                chosen_item = self.random.choice(
                    [x for x, w in self.options.trap_weights.value.items()
                     for _ in range(w)
                     if w != 0]
                )
                total_traps -= 1
            elif len(priority_true_filler) != 0:
                chosen_item = self.random.choice(priority_true_filler)
                priority_true_filler.remove(chosen_item)
                priority_filler.remove(chosen_item)
            elif len(valid_true_filler) != 0:
                chosen_item = self.random.choice(valid_true_filler)
                valid_true_filler.remove(chosen_item)
                valid_filler.remove(chosen_item)
            else:
                chosen_item = self.random.choice(valid_filler_duplicates)
            item_pool.append(self.create_item(chosen_item))

        for _ in range(total_locations - total_items - total_excluded_locations):
            if len(priority_filler) != 0:
                chosen_item = self.random.choice(priority_filler)
                priority_filler.remove(chosen_item)
            elif total_traps > 0:
                chosen_item = self.random.choice(
                    [x for x, w in self.options.trap_weights.value.items()
                     for _ in range(w)
                     if w != 0]
                )
                total_traps -= 1
            elif len(valid_useful) != 0:
                chosen_item = self.random.choice(valid_useful)
                valid_useful.remove(chosen_item)
            elif len(valid_filler) != 0:
                chosen_item = self.random.choice(valid_filler)
                valid_filler.remove(chosen_item)
            else:
                chosen_item = self.random.choice(valid_duplicats)

            if any(group in item_table[chosen_item].item_groups for group in required_itemgroups):
                item_pool.append(self.create_item_with_classification(chosen_item, ItemClassification.progression_deprioritized))
            else:
                item_pool.append(self.create_item(chosen_item))

        for starting_location in starting_locations:
            self.multiworld.push_precollected(self.create_item(starting_location))

        if self.options.required_mission_items.value == self.options.required_mission_items.option_both_mission_and_destination:
            test_state = CollectionState(self.multiworld)
            if sum(1 for location in self.multiworld.get_locations(self.player) if test_state.can_reach(location)) < 3:
                raise OptionError("Sphere 1 contains not enough locations for \"Both Mission and Destination\" mode. Please add more locations.")

        if self.options.random_starting_suit.value == self.options.random_starting_suit.option_static:
            suits = list(name for name, item in item_table.items() if "Suit - Any" in item.item_groups and item.is_allowed(self.enabled_entitlements[self.player]))
            self.push_precollected(self.create_item(self.random.choice(suits)))
        elif self.options.random_starting_suit.value != self.options.random_starting_suit.option_none:
            self.push_precollected(self.create_item("Suit - Random Suit"))

        self.multiworld.itempool.extend(item_pool)

    def fill_hook(self,
                  progitempool: List["Item"],
                  usefulitempool: List["Item"],
                  filleritempool: List["Item"],
                  fill_locations: List["Location"]) -> None:
        #https://discord.com/channels/731205301247803413/1214608557077700720/1453544826254659615
        if self.options.goal_mode.value == self.options.goal_mode.option_mission_completion:
            #(try to) move Goal mission into later spheres, to avoid finding it early and instantly goaling
            progitempool.sort(key = lambda item: item.player == self.player and
             (item.name == "Mission - "+mission_info_table[self.options.goal_mission.current_key].name or
              item.name == "Destination - "+mission_info_table[self.options.goal_mission.current_key].destination))
        else:
            #(try to) move Contract Pieces into later spheres, to avoid them filling up Sphere 1 and failing gen
            progitempool.sort(key = lambda item: item.player == self.player and item.name == "Contract Piece")

    def set_rules(self) -> None:
        match self.options.goal_mode.value:
            case self.options.goal_mode.option_mission_completion | self.options.goal_mode.option_contract_collection_mission_completion:
                self.multiworld.completion_condition[self.player] = lambda state: state.can_reach_location(self.goal_location, self.player)
            case self.options.goal_mode.option_contract_collection | self.options.goal_mode.option_number_of_completions:
                self.multiworld.completion_condition[self.player] = lambda state: state.can_reach_location("All Contract Pieces Collected", self.player)
    
    def fill_slot_data(self):
        slotdata = self.options.as_dict( # copy options for yaml-less Universal Tracker
            "game_version",
            "game_difficulty", "enable_itemsanity", "split_itemsanity", "enable_disguisesanity", "max_sanity_checks_per_mission",
            "enable_target_checks", "remove_goal_mission_locations",
            "random_complications", "min_number_of_complications", "max_number_of_complications", "complications_weights",
            "included_s1_missions", "included_s2_missions", "included_s2_dlc_missions", "included_s3_missions",
            "included_patient_zero_missions", "included_bonus_missions", "included_sniper_missions",
            "excluded_items", "excluded_starting_items", "prioritized_filler", "item_packages",
            "include_sniper_assassin_weapons", "starting_mission", "goal_mode", "goal_rating",
            "goal_mission", "goal_amount", "goal_required_contract_pieces", "goal_additional_contract_pieces",
            "missions_with_check_for_completion", "missions_with_check_for_sa","missions_with_check_for_so",
            "missions_with_check_for_saso", "missions_with_check_for_sna",
            "random_targets", "min_number_of_targets", "max_number_of_targets"
        )
        slotdata["entitlements"] = self.enabled_entitlements[self.player]
        slotdata["starting_mission_name"] = self.options.starting_mission.current_key

        match self.options.game_difficulty.value:
            case self.options.game_difficulty.option_casual:
                slotdata["difficulty"] = "easy"
            case self.options.game_difficulty.option_professional:
                slotdata["difficulty"] = "normal"
            case self.options.game_difficulty.option_master:
                slotdata["difficulty"] = "hard"
        
        slotdata["goal_mode_name"] = self.options.goal_mode.current_key
        match self.options.goal_mode.value:
            case self.options.goal_mode.option_number_of_completions:
                slotdata["goal_rating_name"] = self.options.goal_rating.current_key
                slotdata["goal_location_id"] = self.location_name_to_id["All Contract Pieces Collected"]
            case self.options.goal_mode.option_mission_completion:
                slotdata["goal_location_id"] = self.location_name_to_id[self.goal_location]
                slotdata["goal_mission_name"] = self.options.goal_mission.current_key
                slotdata["goal_rating_name"] = self.options.goal_rating.current_key
            case self.options.goal_mode.option_contract_collection:
                slotdata["goal_location_id"] = self.location_name_to_id["All Contract Pieces Collected"]
            case self.options.goal_mode.option_contract_collection_mission_completion:
                slotdata["goal_location_id"] = self.location_name_to_id[self.goal_location]
                slotdata["goal_mission_name"] = self.options.goal_mission.current_key
                slotdata["goal_rating_name"] = self.options.goal_rating.current_key

        slotdata["targets"] = self.target_slotdata

        slotdata["complications"] = self.complications

        slotdata["gen_version"] = self.world_version.as_simple_string()

        if hasattr(self, "allowed_sanity_checks"):
            #TODO: Discouraged by "world api.md" docs, but found no other way to give that data to UT at the right time
            slotdata["allowed_sanity_checks"] = self.allowed_sanity_checks

        match self.options.random_starting_suit.value:
            case self.options.random_starting_suit.option_none:
                slotdata["random_suit"] = "off"
            case self.options.random_starting_suit.option_static:
                slotdata["random_suit"] = "off"
            case self.options.random_starting_suit.option_dynamic_from_unlocked:
                slotdata["random_suit"] = "from_unlocked"
            case self.options.random_starting_suit.option_dynamic_from_all:
                slotdata["random_suit"] = "from_all"

        return slotdata