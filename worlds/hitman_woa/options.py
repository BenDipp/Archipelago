from dataclasses import dataclass

from schema import Schema
from Options import Choice, ItemSet, OptionCounter, OptionGroup, OptionSet, PerGameCommonOptions, Range, Toggle, Visibility, DefaultOnToggle
from .items import trap_table
from .locations import game_changers_table

class Goal(Choice):
    """The goal condition for your Archipelago run.
    -mission_completion: requires beating a specific mission with a specific rating
    -contract_collection: shuffles a number of \"Contract Piece\" items into the item pool and requires the collection of them to instantly goal
    -contract_collection_mission_completion: requires beating a specific mission with a specific rating, after collecting a certain number of Contract Pieces from the item pool to unlock that mission
    -number_of_completions: forces Contract Pieces to only be placed on beating each mission with a specific rating and requires the collection of a number of them to instantly goal """
    display_name = "Goal"
    option_mission_completion = 2
    option_contract_collection = 3
    option_contract_collection_mission_completion = 4
    option_number_of_completions = 5
    default = 2
    
class GoalDifficulty(Choice):
    """When goal is set to contract_collection_mission_completion or mission_completion, which rating the goal mission needs to be completed with to win.
    When goal is set to number_of_completions, which rating each mission needs to be completed with to gain a Contract Piece."""
    display_name = "Goal Mission Rating"
    option_any = 1
    option_silent_assassin = 2
    option_suit_only = 3
    option_silent_assassin_suit_only = 4
    option_sniper_assassin = 5
    default = 1

class GoalLevel(Choice):
    """When goal is set to mission_completion or contract_collection_mission_completion, which mission is the goal. If the selected mission is not included in the "included_x_missions" options, it will be added to it."""
    display_name = "Goal Mission"
    option_final_test = 0
    option_showstopper = 1
    option_world_of_tomorrow = 2
    option_gilded_cage = 3
    option_club_27 = 4
    option_freedom_fighters = 5
    option_situs_inversus = 6
    option_nightcall = 7
    option_finish_line = 8
    option_three_headed_serpent = 9
    option_chasing_ghost = 10
    option_another_life = 11
    option_ark_society = 12
    option_golden_handshake = 13
    option_last_resort = 14
    option_top_of_world = 15
    option_death_in_family = 16
    option_apex_predator = 17
    option_end_of_era = 18
    option_farewell = 19
    option_untouchable = 20
    option_shadows_in_water = 21
    option_freeform_training = 22
    option_holiday_hoarders = 23
    option_icon = 24
    option_landslide = 25
    option_house_built_on_sand = 26
    option_hokkaido_snow_festival = 27
    option_dartmoor_garden_show = 28
    option_author = 29
    option_source = 30
    option_vector = 31
    option_patient_zero = 32
    option_last_yardbird = 33
    option_pen_and_sword = 34
    option_crime_and_punishment = 35
    default = 20

class GoalAmount(Range):
   """When the goal is set to number_of_completions, how many missions must be beaten with the selected rating to award the goal."""
   display_name = "Goal Amount"
   range_end = 22
   range_start = 1
   default = 5

class RequiredContractPieceAmount(Range):
    """When the goal is set to contract_collection or contract_collection_mission_completion, how many contract pieces are shuffled into the item pool and are required to be collected to award the goal."""
    display_name = "Required Contract Pieces"
    range_end = 100
    range_start = 1
    default = 5

class AdditionalContractPieces(Range):
    """When the goal is set to contract_collection or contract_collection_mission_completion, how many additional contract pieces are added in the item pool."""
    display_name = "Number of Additional Contract Pieces"
    range_end = 100
    range_start = 0
    default = 5

class GameVersion(Choice):
    """
    Items and checks not available on the chosen version will not be included."""
    display_name = "Game Version"
    option_hitman_world_of_assassination = 3
    option_hitman_2 = 2
    option_hitman_1 = 1
    alias_hitman_3 = option_hitman_world_of_assassination
    default = 3


class StartingLevel(Choice):
    """Which mission is unlocked from the start. If the selected mission is not included in the "included_x_missions" options, it will be added to it."""
    display_name = "Starting Mission"
    option_final_test = 0
    option_showstopper = 1
    option_world_of_tomorrow = 2
    option_gilded_cage = 3
    option_club_27 = 4
    option_freedom_fighters = 5
    option_situs_inversus = 6
    option_nightcall = 7
    option_finish_line = 8
    option_three_headed_serpent = 9
    option_chasing_ghost = 10
    option_another_life = 11
    option_ark_society = 12
    option_golden_handshake = 13
    option_last_resort = 14
    option_top_of_world = 15
    option_death_in_family = 16
    option_apex_predator = 17
    option_end_of_era = 18
    option_farewell = 19
    option_untouchable = 20
    option_shadows_in_water = 21
    option_freeform_training = 22
    option_holiday_hoarders = 23
    option_icon = 24
    option_landslide = 25
    option_house_built_on_sand = 26
    option_hokkaido_snow_festival = 27
    option_dartmoor_garden_show = 28
    option_author = 29
    option_source = 30
    option_vector = 31
    option_patient_zero = 32
    option_last_yardbird = 33
    option_pen_and_sword = 34
    option_crime_and_punishment = 35
    default = 0

class IncludedH1Levels(OptionSet):
    """
    Include Locations from the following Hitman 1 Missions in the Location Pool
    valid options: final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus
    """
    display_name = "Included Hitman 1 Missions"
    valid_keys = ["final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus"]
    default = ["final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus"]

class IncludedH2Levels(OptionSet):
    """
    Include Locations from the following Hitman 2 Missions in the Location Pool
    valid options: nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society
    """
    display_name = "Included Hitman 2 Missions"
    valid_keys = ["nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society"]
    default = ["nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society"]

class IncludedH2DLCLevels(OptionSet):
    """
    Include Locations from the following Hitman 2 Expansion Missions in the Location Pool
    valid options: golden_handshake, last_resort
    """
    display_name = "Included Hitman 2 DLC Missions"
    valid_keys = ["golden_handshake", "last_resort"]
    default = []

class IncludedH3Levels(OptionSet):
    """
    Include Locations from the following Hitman 3 Missions in the Location Pool
    valid options: top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water
    """
    display_name = "Included Hitman 3 Missions"
    valid_keys = ["top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water"]
    default = ["top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water"]

class IncludedPatientZeroMissions(OptionSet):
    """
    Include Locations from the following "Patient Zero"-Campaign Missions in the Location Pool
    valid options: source, author, vector, patient_zero
    """
    display_name = "Included Patient Zero Missions"
    valid_keys = ["source", "author", "vector", "patient_zero"]
    default = []

class IncludedBonusMissions(OptionSet):
    """
    Include Locations from the following Bonus Missions in the Location Pool
    valid options: freeform_training, holiday_hoarders, icon, landslide, house_built_on_sand, hokkaido_snow_festival, dartmoor_garden_show
    """
    display_name = "Included Bonus Missions"
    valid_keys = ["freeform_training", "holiday_hoarders", "icon", "landslide", "house_built_on_sand", "hokkaido_snow_festival", "dartmoor_garden_show"]
    default = []

class IncludedSniperMissions(OptionSet):
    """
    Include Locations from the following Sniper Assassin Missions in the Location Pool
    valid options: last_yardbird, pen_and_sword, crime_and_punishment
    """
    display_name = "Included Sniper Assassin Missions"
    valid_keys = ["last_yardbird", "pen_and_sword", "crime_and_punishment"]
    default = []

class CheckForCompletion(OptionSet):
    """Add a check for beating each of the listed missions, regardless of Rating
    valid options: all, final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus, nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society, golden_handshake, last_resort, top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water, freeform_training, holiday_hoarders, icon, landslide, author, house_built_on_sand, source, vector, hokkaido_snow_festival, patient_zero, dartmoor_garden_show, last_yardbird, pen_and_sword, crime_and_punishment"""
    display_name = "Missions with completion checks"
    valid_keys = ["all", "final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus", "nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society", "golden_handshake", "last_resort", "top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water", "freeform_training", "holiday_hoarders", "icon", "landslide", "author", "house_built_on_sand", "source", "vector", "hokkaido_snow_festival", "patient_zero", "dartmoor_garden_show", "last_yardbird", "pen_and_sword", "crime_and_punishment"]
    default = ["all"]

class CheckForSA(OptionSet):
    """Add a check for beating each of the listed missions with a Silent Assassin Rating
    valid options: all, final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus, nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society, golden_handshake, last_resort, top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water, freeform_training, holiday_hoarders, icon, landslide, author, house_built_on_sand, source, vector, hokkaido_snow_festival, patient_zero, dartmoor_garden_show, last_yardbird, pen_and_sword, crime_and_punishment"""
    display_name = "Missions with Silent Assassin checks"
    valid_keys = ["all", "final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus", "nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society", "golden_handshake", "last_resort", "top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water", "freeform_training", "holiday_hoarders", "icon", "landslide", "author", "house_built_on_sand", "source", "vector", "hokkaido_snow_festival", "patient_zero", "dartmoor_garden_show", "last_yardbird", "pen_and_sword", "crime_and_punishment"]

class CheckForSO(OptionSet):
    """Add a check for beating each of the listed missions without using disguises
    valid options: all, final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus, nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society, golden_handshake, last_resort, top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water, freeform_training, holiday_hoarders, icon, landslide, author, house_built_on_sand, source, vector, hokkaido_snow_festival, patient_zero, dartmoor_garden_show, last_yardbird, pen_and_sword, crime_and_punishment"""
    display_name = "Missions with Suit Only checks"
    valid_keys = ["all", "final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus", "nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society", "golden_handshake", "last_resort", "top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water", "freeform_training", "holiday_hoarders", "icon", "landslide", "author", "house_built_on_sand", "source", "vector", "hokkaido_snow_festival", "patient_zero", "dartmoor_garden_show", "last_yardbird", "pen_and_sword", "crime_and_punishment"]

class CheckForSASO(OptionSet):
    """Add a check for beating each of the listed missions with Silent Assassin Rating without using disguises
    valid options: all, final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus, nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society, golden_handshake, last_resort, top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water, freeform_training, holiday_hoarders, icon, landslide, author, house_built_on_sand, source, vector, hokkaido_snow_festival, patient_zero, dartmoor_garden_show, last_yardbird, pen_and_sword, crime_and_punishment"""
    display_name = "Missions with Silent Assassin, Suit Only checks"
    valid_keys = ["all", "final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus", "nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society", "golden_handshake", "last_resort", "top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water", "freeform_training", "holiday_hoarders", "icon", "landslide", "author", "house_built_on_sand", "source", "vector", "hokkaido_snow_festival", "patient_zero", "dartmoor_garden_show", "last_yardbird", "pen_and_sword", "crime_and_punishment"]

class CheckForSnA(OptionSet):
    """Add a check for beating each of the listed missions with Sniper Assassin Rating
    valid options: all, final_test, showstopper, world_of_tomorrow, gilded_cage, club_27, freedom_fighters, situs_inversus, nightcall, finish_line, three_headed_serpent, chasing_ghost, another_life, ark_society, golden_handshake, last_resort, top_of_world, death_in_family, apex_predator, end_of_era, farewell, untouchable, shadows_in_water, freeform_training, holiday_hoarders, icon, landslide, author, house_built_on_sand, source, vector, hokkaido_snow_festival, patient_zero, dartmoor_garden_show, last_yardbird, pen_and_sword, crime_and_punishment"""
    display_name = "Missions with Sniper Assassin checks"
    valid_keys = ["all", "final_test", "showstopper", "world_of_tomorrow", "gilded_cage", "club_27", "freedom_fighters", "situs_inversus", "nightcall", "finish_line", "three_headed_serpent", "chasing_ghost", "another_life", "ark_society", "golden_handshake", "last_resort", "top_of_world", "death_in_family", "apex_predator", "end_of_era", "farewell", "untouchable", "shadows_in_water", "freeform_training", "holiday_hoarders", "icon", "landslide", "author", "house_built_on_sand", "source", "vector", "hokkaido_snow_festival", "patient_zero", "dartmoor_garden_show", "last_yardbird", "pen_and_sword", "crime_and_punishment"]

class CheckForTarget(DefaultOnToggle):
    """Add a check for each Target to be eliminated"""
    display_name = "Enable Target Checks"

class Itemsanity(Toggle):
    """Add a check for each unique item that can be picked up"""
    display_name = "Enable Itemsanity"

class DisguiseSanity(Toggle):
    """Add a check for each unique disguise that can be found in each mission"""
    display_name = "Enable Disguisesanity"

class SplitItemsanity(Toggle):
    """Split the checks from itemsanity by mission (\"Itempickup - Crowbar\" becomes \"Itempickup - Final Test - Crowbar\", \"Itempickup - Showstopper - Crowbar\", \"Itempickup - World of Tomorrow - Crowbar\" etc.)"""
    display_name = "Split Itemsanity"

class MaxNumberOfCheckInLevel(Range):
    """The maximum number of Itemsanity and Disguisesanity checks enabled in each mission.
    If set to 0, no maximum is enforced."""
    display_name = "Max Itemsanity and Disguisesanity checks per Mission"
    range_start = 0
    range_end = 157
    default = 0

class DisableAnnoyingSanityChecks(OptionCounter):
    """
    Removes specific Itemsanity and Disguisesanity locations that are annoying to collect.

        - skip_locations_with_wait_time: Removes locations that require you to wait for NPCs actions (ex. Wristwatch Alarm (Hawks Bay), Beak Staff (Whittleton Creek))
        - skip_locations_with_extra_step: Removes locations that require multiple steps to spawn/obtain (ex. El Matador (Santa Fortuna), 47's Signature Suit with Gloves (Mendoza))
        - skip_locations_carried_by_npcs: Removes locations that require you to kill/pacify an NPC to get an item they are carrying (ex. Cocaine Brick (Miami), Lethal Poison Pill Jar (Paris))
        - skip_locations_requiring_other_items: Removes locations that require items, which require other items like keys (ex. Car Bomb (Miami), Cocaine Souvenir (Santa Fortuna))
        - skip_buried_locations: Removes locations that require items which are buried and need a shovel to be dug up (ex. Cigar Box (Whittleton Creek), Doubloon (Ambrose Island))
    A full list of locations affected by each option can be found in the FAQ: https://github.com/BenDipp/Archipelago/blob/hitman_woa/worlds/hitman_woa/docs/en_hitman_woa.md
    """
    display_name = "Disable Annoying Sanitychecks"
    default = {
        "skip_locations_with_wait_time": 1,
        "skip_locations_with_extra_steps": 1,
        "skip_locations_carried_by_npcs": 0,
        "skip_locations_requiring_other_items": 0,
        "skip_buried_locations": 0
    }
    valid_keys=default
    min = 0
    max = 1

class RemoveGoalLevelChecks(Choice):
    """When goal is set to mission_completion or contract_collection_mission_completion, excludes or removes all sanity-checks in the Goal-Mission
    - Keep: Keep all checks without modification.
    - Exclude: Adds the checks to the list of excluded checks, preventing progression items to be placed there.
    - Remove: Completely removes the checks.
    """
    display_name = "Remove Goal Mission checks"
    option_keep = 0
    option_exclude = 1
    option_remove = 2
    default = 0

class GameDifficulty(Choice):
    """Set the ingame difficulty for all missions:
    - Casual: Unlimited saves, All Mission Story guides available, No surveillance cameras, Less enforcers, Forgiving combat, More items are legal to carry, NPCs are less attentive to sounds.
    - Professional: Unlimited saves, All Mission Story guides available, Surveillance cameras active, Cameras alert guards if illegal activity is spotted, Combat is challenging but fair.
    - Master: One save per mission, No Mission Story guides available, Extra surveillance cameras, Extra enforcers, Ruthless and demanding combat, Bloody eliminations ruin disguises, NPCs are more attentive to sounds.
    """
    display_name = "Game Difficulty"
    option_casual = 0
    option_professional = 1
    option_master = 2
    default = 1

class RandomTargets(Toggle):
    """Should random Targets be assigned to each Mission. For each mission, a random number of targets between min_number_of_targets and max_number_of_targets is chosen. If off, the vanilla targets will be chosen (Note: Untouchable, The Vector and the Sniper Assassin missions will always remain vanilla.)"""
    display_name = "Random Targets"

class MaxRandomTargets(Range):
    """The maximum number of Targets to be assigned to a Mission if Random Targets is active"""
    display_name = "Max Number of Random Targets"
    range_end = 5
    range_start = 1
    default = 2

class MinRandomTargets(Range):
    """The minimum number of Targets to be assigned to a Mission if Random Targets is active"""
    display_name = "Min Number of Random Targets"
    range_end = 5
    range_start = 1
    default = 2

class RandomComplications(Toggle):
    """Should random Complications be assigned to each Mission. For each mission, a random number of complications between min_number_of_complications and max_number_of_complications is chosen (Note: Untouchable will always remain vanilla.)"""
    display_name = "Random Complications"

class MaxComplications(Range):
    """The maximum number of Complications to be assigned to a Mission if Random Complications is active"""
    display_name = "Max Number of Complications"
    range_end = 5
    range_start = 1
    default = 2

class MinComplications(Range):
    """The minimum number of Complications to be assigned to a Mission if Random Complications is active"""
    display_name = "Min Number of Complications"
    range_end = 5
    range_start = 0
    default = 1

class ComplicationWeights(OptionCounter):
    """When Random Complications is active, these weights determine the odds for each complication to be selected.
    If you don't want a specific complication, set its weight to 0."""
    display_name = "Complication Weights"
    min = 0
    default = {
        "No Agility": 1,
        "No Disguises": 1,
        #"All Bodies Hidden": 1,
        "Do Not get Spotted": 1,
        "No Non-Target Civilian Kills or Pacifications": 1,
        "Target Only": 1,
        "5 min Timer": 0,
        #"Hide all Bodies within 90 sec": 0,
        "No Surveillance Recordings": 1,
        "No Bodies Found": 1,
        "Headshots Only": 1,
        "Perfect Shooter": 0,
        "One Disguise Change": 1,
        "One Pacification": 1,
        "If Recorded by Camera, finish in 2 min": 0,
        "No Civilian Casualties": 0,
        "No Balistic Kills": 0,
        "3 min Timer": 0,
        "No Pacifications": 1,
        "Defuse Combat Situations": 0,
        "Accident Kills Only": 0,
        "No Lethal Poison Kills": 1,
    }
    valid_keys = game_changers_table

class TrapPercent(Range):
    """Percentage of filler items to be replaced with traps.
    If you don't want any traps, set this to 0.

    Only available on game version HITMAN 3.
    WARNING: requires ArchipelagoHitmanCompanion, see Setup Guide for more information. """
    #TODO: actually add more information there
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 0

class TrapWeights(OptionCounter):
    """When traps are active, these weights determine the odds for each trap to be selected.
    If you don't want a specific trap, set its weight to 0."""
    display_name = "Trap Weights"
    min = 0
    default = {
        "Trap 1" : 1,
        "Trap 2" : 1,
        "Trap 3" : 1,
        "Trap 4" : 1,
        "Trap 5" : 1,
        "Trap 6" : 1,
        "Trap 7" : 1,
        "Trap 8" : 1,
        "Trap 9" : 1,
        "Trap 10" : 1,
        "Trap 11" : 1,
        "Trap 12" : 1,
        "Trap 13" : 1,
        "Trap 14" : 1,
        "Trap 15" : 1,
        "Trap 16" : 1,
        "Trap 17" : 1,
        "Trap 18" : 1,
        "Trap 19" : 1,
        "Trap 20" : 1
    }
    valid_keys = trap_table

class EnableEverythingItem(Choice):
    """Adds multiple Item Packages one for each type of item (Pistol, Poison, Explosive etc.). 
    When starting a mission with a package equipped, all unlocked 
    and concealable items of that type will be added to 47's pocket. 
    
    The \"in_inventory\" option adds the packages directly to your starting inventory.
    The \"in_itempool\" options adds the packages to the itempool and shuffles them to any check in the multiworld."""
    display_name = "Enable Item Packages"
    option_off = 0
    option_in_inventory = 1
    option_in_itempool = 2
    default = 0

class ExcludedItems(ItemSet):
    """List of Items to not be shuffled the multiworld. 
    Selected Items cannot be obtained ingame. 
    Also accepts Itemgroups (ex.: \"Agency Pickup - Any\", \"Starting Location - Any\")"""
    display_name = "Excluded Items"

class ExcludedStartingItems(ItemSet):
    """List of Items to not be shuffled into the multiworld. 
    Selected Items will always be unlocked ingame. 
    Also accepts Itemgroups (ex.: \"Agency Pickup - Any\", \"Starting Location - Any\")
    If an item is in both excluded_items and excluded_starting_items, excluded_starting_items takes priority."""
    display_name = "Excluded Starting Items"

class IncludedFiller(ItemSet):
    """List of Items to always be shuffled into the multiworld.
    Selected Items will be included before any other non-progression Item, ensuring they are not left out if there are more items than checks.
    Also accepts Itemgroups (ex.: \"Agency Pickup - Any\", \"Starting Location - Any\")"""
    display_name = "Prioritized Filler Items"

class IncludeHeavySnipers(Toggle):
    """Include the Snipers from the Sniper Assassin gamemode in the itempool, making them usable in normal missions.
    Only available on game version HITMAN 3"""
    display_name = "Include Sniper Assassin Weapons"

class IncludeSniperSuits(Toggle):
    """Include Knight and Stones Playermodels from the Sniper Assassin Multiplayer as Suits.
    Only available on game version HITMAN 3"""
    display_name = "Include Sniper Assassin Suits"

class IncludeDeluxeItems(Toggle):
    """Include Items from the HITMAN 3 Deluxe Pack"""
    display_name = "Include Deluxe Pack Items"

class IncludeGOTYItems(DefaultOnToggle):
    """For HITMAN 1: Include Items from the HITMAN 1 Game of the Year Edition"""
    display_name = "Include HITMAN 1 GOTY Items"

class IncludeRequiemItems(Toggle):
    """For HITMAN 1: Include Items from the HITMAN 1 Requiem Pack"""
    display_name = "Include HITMAN 1 Requiem Pack Items"

class IncludeExpansionItems(Toggle):
    """Include Items from the HITMAN 2 Expansion Pack"""
    display_name = "Include Expansion Pass Items"

class IncludeSinsItems(Toggle):
    """Include Items from the HITMAN 3 Seven Deadly Sins Collection"""
    display_name = "Include Seven Deadly Sins Collection Items"

class IncludeLambicItems(Toggle):
    """Include Items from the Splitter Pack"""
    display_name = "Include Splitter Pack Items"

class IncludePenecillinItems(Toggle):
    """Include Items from the Disruptor Pack"""
    display_name = "Include Disruptor Pack Items"

class IncludeSambucaItems(Toggle):
    """Include Items from the Undying Pack"""
    display_name = "Include Undying Pack Items"

class IncludeTomorrowlandItems(Toggle):
    """Include Items from the Drop Pack"""
    display_name = "Include Drop Pack Items"

class IncludeBankerItems(Toggle):
    """Include Items from the Banker Pack"""
    display_name = "Include Banker Pack Items"

class IncludeBruceLeeItems(Toggle):
    """Include Items from the Bruce Lee Pack"""
    display_name = "Include Bruce Lee Pack Items"

class IncludeEminemItems(Toggle):
    """Include Items from the Eminem vs. Slim Shady Pack"""
    display_name = "Include Eminem vs. Slim Shady Pack Items"

class IncludePatientZeroRequiemItems(Toggle):
    """Include Items from the Patient Zero Requiem Pack"""
    display_name = "Include Patient Zero Requiem Pack Items"

class IncludeWizardItems(Toggle):
    """Include Items from the Wizard Pack"""
    display_name = "Include Wizard Pack Items"

class IncludeHerbalistItems(Toggle):
    """Include Items from the Herbalist Pack"""
    display_name = "Include Herbalist Pack Items"

class IncludeShamrockItems(Toggle):
    """Include Items from the Host Pack"""
    display_name = "Include Host Pack Items"

class IncludeTrinityItems(Toggle):
    """Include Items from the Trinity Pack"""
    display_name = "Include Trinity Pack Items"

class IncludeConcreteArtItems(Toggle):
    """Include Items from the Street Art Pack"""
    display_name = "Include Street Art Pack Items"

class IncludeMakeshiftItems(Toggle):
    """Include Items from the Makeshift Pack"""
    display_name = "Include Makeshift Pack Items"

class IncludeSportsItems(Toggle):
    """Include Items from the World Champions Pack"""
    display_name = "Include World Champions Pack Items"

class IncludeGetawayItems(Toggle):
    """Include Items from the Getaway Pack"""
    display_name = "Include Getaway Pack Items"

class IncludeAlterEgoItems(Toggle):
    """Include Items from the Alter Ego Pack"""
    display_name = "Include Alter Ego Pack Items"

class IncludeRockstarItems(Toggle):
    """Include Items from the Rockstar Pack"""
    display_name = "Include Rockstar Pack Items"

class IncludeH2LegacyItems(Toggle):
    """For HITMAN 2: Include Items from the HITMAN Legacy Pack"""
    display_name = "Include HITMAN 2 Legacy Pack Items"

class IncludeH2SilverItems(Toggle):
    """For HITMAN 2: Include Items from the HITMAN 2 Silver Edition"""
    display_name = "Include HITMAN 2 Silver Edition Items"

class IncludeH2GoldItems(Toggle):
    """For HITMAN 2: Include Items from the HITMAN 2 Gold Edition"""
    display_name = "Include HITMAN 2 Gold Edition Items"

class IncludeFreelancerItems(DefaultOnToggle):
    """Include Items from the Freelancer mode. 
    (Only missing if you are playing on HITMAN World of Assassination Part One)"""
    display_name = "Include Freelancer Items"

@dataclass
class HitmanOptions(PerGameCommonOptions):
    game_version: GameVersion
    game_difficulty: GameDifficulty
    enable_itemsanity: Itemsanity
    split_itemsanity: SplitItemsanity
    enable_disguisesanity: DisguiseSanity
    max_sanity_checks_per_mission: MaxNumberOfCheckInLevel
    enable_target_checks : CheckForTarget
    remove_goal_mission_locations : RemoveGoalLevelChecks
    disable_annoying_locations: DisableAnnoyingSanityChecks

    random_complications : RandomComplications
    min_number_of_complications: MinComplications
    max_number_of_complications: MaxComplications
    complications_weights : ComplicationWeights

    included_s1_missions: IncludedH1Levels
    included_s2_missions: IncludedH2Levels
    included_s2_dlc_missions: IncludedH2DLCLevels
    included_s3_missions: IncludedH3Levels
    included_patient_zero_missions: IncludedPatientZeroMissions
    included_bonus_missions: IncludedBonusMissions
    included_sniper_missions: IncludedSniperMissions

    excluded_items: ExcludedItems
    excluded_starting_items: ExcludedStartingItems
    prioritized_filler: IncludedFiller
    item_packages: EnableEverythingItem
    include_sniper_assassin_weapons: IncludeHeavySnipers

    trap_percentage: TrapPercent
    trap_weights: TrapWeights

    starting_mission: StartingLevel
    goal_mode: Goal
    goal_rating: GoalDifficulty
    goal_mission: GoalLevel
    goal_amount: GoalAmount
    goal_required_contract_pieces: RequiredContractPieceAmount
    goal_additional_contract_pieces: AdditionalContractPieces

    missions_with_check_for_completion: CheckForCompletion
    missions_with_check_for_sa: CheckForSA
    missions_with_check_for_so: CheckForSO
    missions_with_check_for_saso: CheckForSASO
    missions_with_check_for_sna: CheckForSnA

    random_targets: RandomTargets
    min_number_of_targets: MinRandomTargets
    max_number_of_targets: MaxRandomTargets

    include_sniper_suits:IncludeSniperSuits

    include_h1goty_items: IncludeGOTYItems
    include_requiempack_items:IncludeRequiemItems

    include_freelancer_items: IncludeFreelancerItems
    include_deluxe_items: IncludeDeluxeItems
    include_h2_expansion_items: IncludeExpansionItems
    include_sins_items: IncludeSinsItems

    include_splitter_items: IncludeLambicItems
    include_disruptor_items: IncludePenecillinItems
    include_undying_items: IncludeSambucaItems
    include_drop_items: IncludeTomorrowlandItems
    include_banker_items: IncludeBankerItems
    include_bruce_lee_items: IncludeBruceLeeItems
    include_eminem_items: IncludeEminemItems
    include_jovovich_items: IncludePatientZeroRequiemItems
    include_wizard_items: IncludeWizardItems
    include_herbalist_items: IncludeHerbalistItems
    include_shamrock_items: IncludeShamrockItems

    include_trinity_items: IncludeTrinityItems
    include_street_art_items: IncludeConcreteArtItems
    include_makeshift_items: IncludeMakeshiftItems
    include_sports_items: IncludeSportsItems
    include_getaway_items: IncludeGetawayItems
    include_alterego_items:IncludeAlterEgoItems
    include_rockstar_items:IncludeRockstarItems

    include_h2_silver_items: IncludeH2SilverItems
    include_h2_gold_items: IncludeH2GoldItems
    include_h2_legacy_items: IncludeH2LegacyItems

option_groups = [
        OptionGroup("Ingame Settings",[
            GameVersion,
            GameDifficulty,
            RandomTargets,
            MinRandomTargets,
            MaxRandomTargets,
            RandomComplications,
            MinComplications,
            MaxComplications,
            ComplicationWeights
        ]),
        OptionGroup("Mission Settings",[
            IncludedH1Levels,
            IncludedH2Levels,
            IncludedH2DLCLevels,
            IncludedH3Levels,
            IncludedPatientZeroMissions,
            IncludedBonusMissions,
            IncludedSniperMissions,
            StartingLevel
        ]),
        OptionGroup("Enabled Checks",[
            CheckForTarget,
            Itemsanity,
            SplitItemsanity,
            DisguiseSanity,
            MaxNumberOfCheckInLevel,
            DisableAnnoyingSanityChecks,
            CheckForCompletion,
            CheckForSA,
            CheckForSO,
            CheckForSASO,
            CheckForSnA
        ]),
        OptionGroup("Goal Settings",[
            Goal,
            GoalLevel,
            GoalDifficulty,
            RemoveGoalLevelChecks,
            GoalAmount,
            RequiredContractPieceAmount,
            AdditionalContractPieces
        ]),
        OptionGroup("Item Settings",[
            EnableEverythingItem,
            ExcludedItems,
            ExcludedStartingItems,
            IncludedFiller,
            IncludeHeavySnipers,
            TrapPercent,
            TrapWeights,
            IncludeSniperSuits
        ]),
        OptionGroup("Included Items from HITMAN 3/WoA DLC",[
            IncludeFreelancerItems,
            IncludeDeluxeItems,
            IncludeExpansionItems,
            IncludeSinsItems,
            IncludeConcreteArtItems,
            IncludeMakeshiftItems,
            IncludeSportsItems,
            IncludeGetawayItems,
            IncludeAlterEgoItems,
            IncludeRockstarItems,
            IncludeTrinityItems,
            IncludeLambicItems,
            IncludePenecillinItems,
            IncludeSambucaItems,
            IncludeTomorrowlandItems,
            IncludeBankerItems,
            IncludeBruceLeeItems,
            IncludeEminemItems,
            IncludePatientZeroRequiemItems,
            IncludeWizardItems,
            IncludeHerbalistItems,
            IncludeShamrockItems
        ]),
        OptionGroup("Included Items from HITMAN 2 DLC",[
            IncludeH2SilverItems,
            IncludeH2GoldItems,
            IncludeH2LegacyItems
        ]),
        OptionGroup("Included Items from HITMAN 1 DLC",[
            IncludeGOTYItems,
            IncludeRequiemItems
        ])
    ]