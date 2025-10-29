Backend (app.py) Modifications:

Enhance TradingApp.active_strategies:

In TradingApp.__init__, keep self.active_strategies = {}. This dictionary will store the currently running strategy instances and their associated background tasks. The key should be a unique identifier for the strategy (e.g., f"{symbol}_{timeframe}"). The value could be a dictionary like {'instance': strategy_instance, 'task': asyncio_task}.
Modify go_online and go_offline Endpoints/Methods:

These methods should now manage the lifecycle of all strategies listed in self.strategies_filepaths.
go_online(): Iterate through self.strategies_filepaths. For each file path, load the module, get the strategy class, instantiate it, and create an asyncio.Task to run its main logic (which will include connecting to the WebSocket). Store the instance and task in self.active_strategies. Handle cases where a strategy is already active.
go_offline(): Iterate through self.active_strategies. For each running strategy's task, cancel it (task.cancel()) and await its completion. Then clear the self.active_strategies dictionary.
Implement New Backend Endpoints:

/api/strategies/available (GET):

This endpoint will return a list of all strategy files saved in STRATEGIES_SAVE_DIR (from self.strategies_filepaths).
For each saved strategy, determine if it's currently running by checking if its unique ID (e.g., f"{symbol}_{timeframe}" derived from the file content) exists as a key in self.active_strategies.
Return a list of objects, each representing a strategy, including its file name, unique ID, name, symbol, timeframe, and current status ('active' or 'paused').
/api/strategies/start/{strategy_id} (POST):

Accept the unique strategy_id (e.g., symbol_timeframe) as a path parameter.
Find the corresponding file path in self.strategies_filepaths based on the ID.
If found and the strategy is not already in self.active_strategies:
Load the module and get the strategy class.
Instantiate the strategy class (you might need to pass self (the TradingApp instance) to the strategy's __init__ or a run method so it can access the websocket_manager, logger, etc.).
Create an asyncio.Task to run the strategy's main async method (e.g., strategy_instance.run()).
Store the strategy instance and the task in self.active_strategies using the strategy_id.
Return a success message.
If not found or already active, return an appropriate error or message.
/api/strategies/stop/{strategy_id} (POST):

Accept the unique strategy_id as a path parameter.
If the strategy_id exists in self.active_strategies:
Get the task from self.active_strategies.
Cancel the task (task.cancel()).
await the task to ensure it cleans up.
Remove the entry from self.active_strategies.
Return a success message.
If not active, return an appropriate message.
/api/strategies/delete/{file_name} (POST):

Accept the file_name as a path parameter or in the request body.
Construct the full file path.
Check if any strategy in self.active_strategies corresponds to this file path. If it's active, return an error indicating it must be stopped first.
If not active:
Remove the file path from self.strategies_filepaths.
Delete the actual .py file from the STRATEGIES_SAVE_DIR.
Return a success message.
If the file doesn't exist or is active, return an appropriate message/error.
/api/add_strategy_file (POST): (Keep this, maybe rename for clarity)

This endpoint already saves the file and adds the path to self.strategies_filepaths. This is correct for making the strategy available. It should return the saved file path and the strategy's unique ID (derived from parsing the file content) so the frontend knows how to refer to it.
Modify Strategy Classes (BaseStrategy and subclasses):

Add a unique identifier property, e.g., self.id = f"{self.symbol}_{self.timeframe}", set in the strategy's __init__.
Add an async method, e.g., async def run(self, trading_app):, which contains the main logic for the strategy, including subscribing to WebSocket streams via trading_app.websocket_manager and processing data. This method should run indefinitely until cancelled.
Modify your websocket.py's Websocket class to manage multiple streams and route incoming messages to the correct strategy instances based on their subscriptions. It will need methods like subscribe_strategy(strategy_instance) and unsubscribe_strategy(strategy_instance).
Frontend (script.js) Modifications:

Fetch Strategies on Load/Refresh:

In your DOMContentLoaded listener (or initializeDashboard), after fetching initial config, call the new /api/strategies/available endpoint.
Clear the existing strategy cards in the UI.
Iterate through the list of strategies returned by the backend. For each strategy, call your addStrategyCard function, passing the data received from the backend (including ID, name, asset, status, file name).
Modify addStrategyCard:

This function should now accept a strategy object directly from the backend API response.
Use the strategy.id from the backend as the data-strategy-id attribute on the card.
Use the strategy.fileName from the backend as the data-file-name attribute on the card (needed for deletion).
Set the initial status text and toggle button icon/state based on strategy.status from the backend data.
Attach event listeners to the toggle and delete buttons that call new functions (startStrategy, stopStrategy, deleteStrategy) passing the strategy.id or strategy.fileName.
Implement New Frontend Functions:

fetchAndDisplayStrategies():

An async function that calls the /api/strategies/available endpoint.
Clears the current strategy cards in the UI.
Iterates through the response data and calls addStrategyCard for each strategy.
Call this function whenever the list of strategies or their status might have changed on the backend (after page load, adding a strategy, starting/stopping a strategy, deleting a strategy, global online/offline toggle).
startStrategy(strategyId):

An async function that takes a strategyId.
Calls the backend endpoint /api/strategies/start/{strategyId} using a POST request.
After receiving the response, call fetchAndDisplayStrategies() to update the UI based on the backend's confirmed state.
stopStrategy(strategyId):

An async function that takes a strategyId.
Calls the backend endpoint /api/strategies/stop/{strategyId} using a POST request.
After receiving the response, call fetchAndDisplayStrategies() to update the UI.
deleteStrategy(fileName):

An async function that takes a fileName.
Show a confirmation dialog.
If confirmed, call the backend endpoint /api/strategies/delete/{fileName} using a POST request.
After receiving the response, call fetchAndDisplayStrategies() to update the UI.
Update "Add Strategy" File Input Listener:

The existing logic correctly reads the file and sends it to /add_strategy_to_list.
After the successful response from /add_strategy_to_list, instead of calling addStrategyCard directly with client-side data, call fetchAndDisplayStrategies() to refresh the entire list from the backend. The newly added strategy will appear in the list with a 'paused' status.
Update "Start/Stop Trading" Button Listener:

Modify this listener to call the backend endpoints /go_online or /go_offline.
After receiving the response from the backend, call fetchAndDisplayStrategies() to update the status of all strategy cards in the UI based on which strategies the backend successfully started or stopped.
By implementing these steps, your frontend will always query the backend for the current state of strategies on load and after any action, ensuring synchronization and preventing duplicates or incorrect statuses after a refresh. The backend becomes the authoritative source for strategy management.