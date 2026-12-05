import asyncio
import json

import threading
import time
import typing
import requests

from CommonClient import ClientCommandProcessor, get_base_parser, handle_url_arg, server_loop, gui_enabled, logger
from NetUtils import ClientStatus, NetworkItem
from settings import get_settings

from worlds import AutoWorldRegister
from .items import item_table, base_id
from .locations import mission_info_table, item_pickup_location_table, split_item_pickup_location_table, level_completion_location_table, target_kill_location_table, disguise_location_table

tracker_loaded = False
try:
    from worlds.tracker.TrackerClient import TrackerGameContext as SuperContext, load_json

    tracker_loaded = True
except ModuleNotFoundError:
    from CommonClient import CommonContext as SuperContext

class HitmanCommandProcessor(ClientCommandProcessor):
    def __init__(self, ctx: SuperContext):
        super().__init__(ctx)

class HitmanContext(SuperContext):
    command_processor = HitmanCommandProcessor
    game = "HITMAN World of Assassination"
    tags = {"AP"}
    items_handling = 0b111
    want_slot_data = True
    slot_data = {}
    collected_contract_pieces = 0
    sse_thread = None
    sse_response = None
    peacock_url = "http://"+get_settings().hitman_woa_options.peacock_url+ "/_wf/archipelago"
    current_seed = None

    async def connect(self, address: typing.Optional[str] = None) -> None:
        # check if Peacock is running
        logger.info("Testing connection to Peacock...")
        try:
            r = requests.get(self.peacock_url)
            r.raise_for_status()
        except Exception as e:
            self.print_error("No response from Peacock, please make sure the Peacock server is running before connecting.")
            return
        logger.info("Peacock connection established.")            

        await super().connect(address)

    async def server_auth(self, password_requested: bool = False):
        if password_requested and not self.password:
            await super(HitmanContext, self).server_auth(password_requested)
        await self.get_username()
        await self.send_connect(game=self.game) 

    def on_package(self, cmd: str, args: dict):
        super().on_package(cmd, args) #keep Universal Tracker in the loop
        match cmd:
            case "Connected":
                self.collected_contract_pieces = 0
                self.slot_data = None

                self.game = self.slot_info[self.slot].game
                self.slot_data = args["slot_data"]

                if tracker_loaded:
                    #for map tab in UT, give Events insight into which location was already checked
                    self.tracker_core.multiworld.hitman_client_checked_locations = self.checked_locations

                    #add/remove UT map locations based on master difficulty in yaml
                    new_locations = self.tracker_world.map_page_locations.copy()
                    if "master" in self.slot_data["entitlements"]:
                        new_locations.remove("locations/itempickup_map_non_master_locations.json")

                    self.locs = []
                    for loc_page in new_locations:
                        self.locs += load_json(self.tracker_core.get_current_world().__class__.__module__, f"/{self.tracker_world.map_page_folder}/{loc_page}")

                    #force reload the map
                    self.load_map(1)
                    self.load_map(0)
                try:
                    self.check_versions()
                    self.set_slot_data()
                    self.set_goal()
                    self.process_checked_locations(args["checked_locations"])
                    self.sse_thread = threading.Thread(name="SSE-Thread",target=self.periodically_get_checks, daemon=True)
                    self.sse_thread.start()
                except RuntimeError as e:
                    asyncio.run_coroutine_threadsafe(self.disconnect(False), asyncio.get_running_loop())
            case "ReceivedItems":
                self.process_recieved_items(args["items"])
            case "RoomUpdate":
                self.process_checked_locations(args.get("checked_locations",[]))
            case "PrintJSON"| "Retrieved" |  "Bounced" | "SetReply" | "DataPackage":
                pass
            case "RoomInfo":
                self.current_seed = args["seed_name"]
            case _:
                print("Not implemented cmd: "+cmd+", with args: "+str(args))

    async def disconnect(self, allow_autoreconnect: bool = False):
        if self.sse_response is not None:
            requests.get(self.peacock_url+"/abortSSE")

        await super().disconnect(allow_autoreconnect)

    def make_gui(self):
        ui = super().make_gui()
        ui.base_title = "Archipelago HITMAN Client"
        return ui

    def check_versions(self):
        gen_version = self.slot_data.get("gen_version","older than 0.8.0")
        client_version = AutoWorldRegister.world_types[self.game].world_version.as_simple_string()
        peacock_version = "older than 0.9.0"
        try:
            r = requests.get(self.peacock_url+"/version")
            r.raise_for_status()
            peacock_version = str(r.text)
        except Exception as e:
            print("Error getting peacock version", e)

        if peacock_version != client_version or peacock_version != gen_version:
            self.print_error("Version mismatch detected! If you encounter any issues, please make sure that the Hitman AP Client, Peacock Plugin and APWorld used for generation are the same version.")
            self.print_error("Peacock Plugin: "+peacock_version)
            self.print_error("Client APWorld: "+client_version)
            self.print_error("APWorld used during generation: "+gen_version)

    def set_slot_data(self):
        logger.info("Sending Slot Data to Peacock...")
        try:
            cares_about_goal_rating = self.slot_data["goal_mode_name"] == "mission_completion" or\
                    self.slot_data["goal_mode_name"] == "contract_collection_mission_completion"

            enabled_missions = self.slot_data["included_s1_missions"]+\
            self.slot_data["included_s2_missions"]+\
            self.slot_data["included_s2_dlc_missions"]+\
            self.slot_data["included_s3_missions"]+\
            self.slot_data["included_patient_zero_missions"]+\
            self.slot_data["included_bonus_missions"]+\
            self.slot_data["included_sniper_missions"]+\
            [self.slot_data["starting_mission_name"]]

            if(cares_about_goal_rating):
                enabled_missions.append(self.slot_data["goal_mission_name"])

            mission_data = {}
            targets = self.slot_data.get("targets","vanilla")
            if targets != "vanilla":
                targets = targets.split("-")

            complications = self.slot_data.get("complications","vanilla")
            if complications != "vanilla":
                complications = complications.split("-")

            i = 0
            for mission in mission_info_table:
                mission_object = {}
                if mission in enabled_missions:
                    mission_object["enabled"] = True
                    if complications != "vanilla":
                        mission_object["complications"] = list(x for x in complications[i].split("_") if x != "")
                    else:
                        mission_object["complications"] = []

                    if targets != "vanilla" and targets[i] != "":
                        mission_object["targets"] = list(x for x in targets[i].split("_") if x != "")

                else:
                    mission_object["enabled"] = False
                
                mission_data[mission_info_table[mission].name] = mission_object
                i = i+1

            all_checks = {
                "itemPickupChecks":[],
                "splitItemPickupChecks":[],
                "completionChecks":[],
                "eliminationChecks":[],
                "disguiseChecks":[]
            }
            for id in list(x-base_id for x in self.server_locations):
                location_name = self.location_names.lookup_in_game(id+base_id)
                if location_name in item_pickup_location_table:
                    all_checks["itemPickupChecks"].append(id)
                elif location_name in split_item_pickup_location_table:
                    all_checks["splitItemPickupChecks"].append(id)
                elif location_name in level_completion_location_table:
                    all_checks["completionChecks"].append(id)
                elif location_name in target_kill_location_table:
                    all_checks["eliminationChecks"].append(id)
                elif location_name in disguise_location_table:
                    all_checks["disguiseChecks"].append(id)
            
            all_checks["itemPickupChecks"].sort()
            all_checks["splitItemPickupChecks"].sort()
            all_checks["completionChecks"].sort()
            all_checks["eliminationChecks"].sort()
            all_checks["disguiseChecks"].sort()

            r = requests.post(
                self.peacock_url+"/setData",
                json={
                    "difficulty":self.slot_data.get("difficulty","normal"),
                    "seed":self.current_seed,
                    "everythingItemInInventory":self.slot_data.get("item_packages","") == 1, #option_in_inventory
                    "checks":all_checks,
                    "missions":mission_data,
                    "genVersion":self.slot_data.get("gen_version","pre-0.8.0"),
                    "clientVersion":AutoWorldRegister.world_types[self.game].world_version.as_simple_string()
                    #TODO: consolidate goal into this
                })
            r.raise_for_status()
            logger.info("Slot Data sent.")
        except Exception as e:
            self.print_error("No response when sending slot data to Peacock, disconnecting")
            print("Error sending slot data:", e)
            raise RuntimeError()
        
    def set_goal(self):
        try:
            #Hotfix for compatibility with 0.8.0 and 0.8.1 generated worlds. TODO: Can be removed next major version
            if self.slot_data.get("gen_version","pre-0.8.0") == "0.8.1" or self.slot_data.get("gen_version","pre-0.8.0") == "0.8.0":
                self.slot_data["goal_mode_name"] = self.slot_data.get("goal_mode","N/A")
                self.slot_data["goal_rating_name"] = self.slot_data.get("goal_rating", "N/A")

            match self.slot_data.get("goal_mode_name"):
                case "mission_completion":
                    goal_data = self.slot_data["goal_mission_name"]
                    more_goal_data = self.slot_data.get("goal_rating_name")
                    even_more_goal_data = "none"
                case "contract_collection":
                    goal_data = self.slot_data["goal_required_contract_pieces"]
                    more_goal_data = "none"
                    even_more_goal_data = "none"
                case "contract_collection_mission_completion":
                    goal_data = self.slot_data["goal_required_contract_pieces"]
                    more_goal_data = self.slot_data["goal_mission_name"]
                    even_more_goal_data = self.slot_data.get("goal_rating_name")
                case "number_of_completions":
                    goal_data = self.slot_data["goal_amount"]
                    more_goal_data = self.slot_data.get("goal_rating_name")
                    even_more_goal_data = "none"

            logger.info("Sending Goal information...")
            r = requests.get(self.peacock_url+"/setGoal/"+self.slot_data.get("goal_mode_name")+"/"+str(goal_data)+"/"+str(more_goal_data)+"/"+str(even_more_goal_data))
            r.raise_for_status()
            logger.info("Goal information sent.")
        except Exception as e:
            self.print_error("No response when sending Goal Data to Peacock, disconnecting!")
            print("Error sending goal info:", e)
            raise RuntimeError()

    def process_recieved_items(self, items:list[NetworkItem]):
        itemIds = []
        for item in items:
            itemIds.append(item.item - base_id)
            if item.item == base_id + item_table["Contract Piece"].id:
                self.collected_contract_pieces += 1

            if len(itemIds) > 500:
                self.send_items(itemIds)
                itemIds = []
        
        self.send_items(itemIds)
          
    def send_items(self, itemIds:list[int]):
        try:
            r = requests.post(self.peacock_url+"/sendItems?items="+str(itemIds)) 
            r.raise_for_status()
        except Exception as e:
            self.print_error("No response when sending Items to Peacock, disconnecting!")
            asyncio.run_coroutine_threadsafe(self.disconnect(False), asyncio.get_running_loop())
 
    def process_checked_locations(self, locations:list[int]):
        locationIds = []
        for locationId in locations:
            if locationId == self.slot_data["goal_location_id"]:
                continue #If goal was collected or cheated, don't let Peacock know
                        #so challange remains completeable and thus goalable (don't check for goal here, as a collect could goal you)

            locationIds.append(locationId-base_id)

            if len(locationIds) > 500:
                self.send_checked_locations(locationIds)
                locationIds = []
        
        self.send_checked_locations(locationIds)

    def send_checked_locations(self, locationIds:list[int]):
        try:
            r = requests.post(self.peacock_url+"/sendCheckedLocations?items="+str(locationIds)) 
            r.raise_for_status()
        except Exception as e:
            self.print_error("No response when sending checked Locations to Peacock, disconnecting")
            asyncio.run_coroutine_threadsafe(self.disconnect(False), asyncio.get_running_loop())

    def periodically_get_checks(self):
        try:
            response = requests.get(f"{self.peacock_url}/SSE", stream=True)
            self.sse_response = response
            response.raise_for_status()
            for line in response.iter_lines():
                if not line:
                    continue
                message = json.loads(str(line).split("data:")[1].strip("'"))
                match message["id"]:
                    case "checkedLocation":
                        if int(message["location"]) < base_id:
                            message["location"] = int(message["location"]) + base_id
                        asyncio.run(self.check_locations([message["location"]]))
                        if self.slot_data["goal_location_id"] == message["location"]:
                            asyncio.run(self.send_msgs([{"cmd": "StatusUpdate", "status": ClientStatus.CLIENT_GOAL}]))
                    case "autoTabLocation":
                        if tracker_loaded and self.auto_tab:
                            print("tabbing to "+message["map"])
                            if message["map"] == "overview":
                                asyncio.run(self.send_msgs([{
                                    "cmd": "Set",
                                    "key": f"{self.slot}_{self.team}_UT_MAP",
                                    "operations": [{"operation": "replace", "value": "overview"}]
                                }]))
                            else:
                                #TODO: double check if this is still nececery after renameing UT map names, saving message["map"] might suffice now
                                new_map = next(key for key, value in mission_info_table.items() if value.name == message["map"])
                                asyncio.run(self.send_msgs([{
                                    "cmd": "Set",
                                    "key": f"{self.slot}_{self.team}_UT_MAP",
                                    "operations": [{"operation":"replace", "value": new_map}]}]))
                            self.updateTracker()
                    case "text":
                        print(message["text"])
                    case _:
                        print("unknown SSE message: "+str(message))

            self.sse_response = None
        except Exception as e:
            print("Error in SSE thread:", e)
            self.print_error("No response when trying to get Checks from Peacock, disconnecting")

            self.sse_response = None
            asyncio.run(self.disconnect(False))

    def print_error(self, text:str):
        self.ui.print_json([{"text":text,"type":"color","color":"red"}])

async def main(args):
    ctx = HitmanContext(args.connect, args.password)
    ctx.auth = args.name

    ctx.server_task = asyncio.create_task(server_loop(ctx), name="server loop")

    if tracker_loaded:
        ctx.run_generator()
    if gui_enabled:
        ctx.run_gui()
    ctx.run_cli()

    await ctx.exit_event.wait()
    await ctx.shutdown()

def launch(*args):
    import colorama

    parser = get_base_parser(description="HITMAN Archipelago Client, for interfacing with a Peacock server.")
    parser.add_argument('--name', default=None, help="Slot Name to connect as.")
    parser.add_argument("url", nargs="?", help="Archipelago connection url")
    args = parser.parse_args(args)

    args = handle_url_arg(args, parser=parser)

    # use colorama to display colored text highlighting on windows
    colorama.init()

    asyncio.run(main(args))
    colorama.deinit()
