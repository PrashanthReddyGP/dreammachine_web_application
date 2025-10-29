// =================================================================================
// DreamMachine Dashboard Script
// Author: [Your Name/Organization]
// Version: 1.1.0
// Last Updated: [Current Date]
// Description: Frontend JavaScript for the DreamMachine trading dashboard.
// Handles UI interactions, WebSocket communication for logs, and API calls to the backend.
// =================================================================================

document.addEventListener('DOMContentLoaded', () => {
    // -----------------------------------------------------------------------------
    // I. CONFIGURATION & STATE VARIABLES
    // -----------------------------------------------------------------------------

    // --- DOM Element Selectors ---
    const tabButtons = document.querySelectorAll('.tab-button');
    const refreshApiBtn = document.getElementById('refresh-api-btn');
    const addStrategyBtn = document.getElementById('add-strategy-btn');
    const downloadLogBtn = document.getElementById('download-log-btn');
    const activityListUl = document.getElementById('activity-list-ul');
    const currentDateTimeSpan = document.getElementById('current-datetime');
    const openPositionsCountSpan = document.getElementById('open-positions-count'); // Used by updatePositionsDisplay

    const leftPanel = document.getElementById('left-panel');
    const middlePanel = document.getElementById('middle-panel');
    const rightPanel = document.getElementById('right-panel');
    const mainContentArea = document.getElementById('main-content-area');
    const bottomPanel = document.getElementById('bottom-panel');

    const saveWorkspaceBtn = document.getElementById('save-workspace-btn');
    const resetWorkspaceBtn = document.getElementById('reset-workspace-btn');

    const strategiesListContainer = document.getElementById('strategies-list-container');
    const noStrategiesPlaceholder = document.getElementById('no-strategies-placeholder');

    const dashboardToggleBtn = document.getElementById('dashboard-toggle-btn');
    const onlineStatusSpan = document.querySelector('.online-status'); // General online/offline status

    const apiKeyInput = document.getElementById('api-key');
    const secretKeyInput = document.getElementById('secret-key');

    // --- State Variables ---
    const WORKSPACE_STORAGE_KEY = 'dreamMachineWorkspaceSettings_v1';
    let strategyIdCounter = 0; // For unique client-side strategy card IDs
    let hasCalledApiAt0Seconds = false; // Flag for timed API calls

    // WebSocket State
    let logWebSocket = null; // Holds the WebSocket instance for log updates
    let logWebSocketReconnectAttempts = 0;
    const MAX_LOG_WS_RECONNECT_ATTEMPTS = 10; // Max attempts before stopping auto-reconnect
    const LOG_WS_RECONNECT_BASE_DELAY = 2000; // 2 seconds base, increases with attempts

    // Hidden file input for strategy uploads
    const fileInput = document.createElement('input');
    fileInput.type = 'file';
    fileInput.style.display = 'none';
    fileInput.accept = '.py'; // Restrict to Python files
    fileInput.multiple = true; // Allow multiple file selection
    document.body.appendChild(fileInput); // Add to body to be able to trigger click

    // -----------------------------------------------------------------------------
    // II. INITIALIZATION
    // -----------------------------------------------------------------------------

    function initializeDashboard() {
        addLogEntry('Initializing DreamMachine dashboard...', 'info');

        // Time and UI Updates
        updateTime();
        setInterval(updateTime, 1000); // Update time every second
        // setInterval(checkTimeAndCallApi, 1000); // Check for timed API calls every second

        timedMetricsLoop();

        // Workspace and Layout
        initVerticalResizers();
        initHorizontalResizer();
        loadWorkspace();

        // API and WebSocket Connections
        fetchInitialConfig(); // Load API keys if stored
        connectLogWebSocket(); // Establish WebSocket connection for logs
        callTimedApiFunction(); // Initial fetch of PnL, balance, positions

        // Setup Event Listeners
        setupEventListeners();

        addLogEntry('Dashboard initialized successfully.', 'info');
    }

    initializeDashboard(); // Entry point

    // -----------------------------------------------------------------------------
    // III. WEB SOCKETS (LOGS)
    // -----------------------------------------------------------------------------

    /**
     * Establishes and manages the WebSocket connection for receiving log updates.
     */
    function connectLogWebSocket() {
        if (logWebSocket && logWebSocket.readyState === WebSocket.OPEN) {
            console.info('Log WebSocket is already open.');
            return;
        }

        if (logWebSocketReconnectAttempts >= MAX_LOG_WS_RECONNECT_ATTEMPTS) {
            addLogEntry(`Max WebSocket reconnect attempts (${MAX_LOG_WS_RECONNECT_ATTEMPTS}) reached. Please check server or refresh.`, 'error');
            console.error('Max Log WebSocket reconnect attempts reached.');
            return;
        }

        const protocol = window.location.protocol === 'https:' ? 'wss://' : 'ws://';
        const host = window.location.host; // e.g., "127.0.0.1:8000"
        const websocketUrl = `${protocol}${host}/ws/log_updates`;

        addLogEntry(`Attempting to connect to log service: ${websocketUrl}`, 'info');
        logWebSocket = new WebSocket(websocketUrl);

        logWebSocket.onopen = (event) => {
            console.info('Log WebSocket connection opened:', event);
            addLogEntry('Connected to log updates service.', 'important');
            logWebSocketReconnectAttempts = 0; // Reset attempts on successful connection
        };

        logWebSocket.onmessage = (event) => {
            const receivedMessage = event.data;
            // Backend log handler sends plain strings by default.
            // If backend sends JSON like {"message": "...", "level": "..."}, parsing is needed.
            // For now, assume plain string.
            addLogEntry(receivedMessage, 'info'); // Defaulting to 'info', adjust if backend sends level
        };

        logWebSocket.onerror = (event) => {
            console.error('Log WebSocket error:', event);
            addLogEntry('Log WebSocket connection error. See browser console for details.', 'error');
            // onclose will usually be triggered after an error, handling reconnection there.
        };

        logWebSocket.onclose = (event) => {
            console.warn('Log WebSocket connection closed:', event);
            const reason = `Code: ${event.code}, Reason: ${event.reason || 'No reason provided'}`;
            if (event.wasClean) {
                addLogEntry(`Log WebSocket closed cleanly. ${reason}`, 'info');
            } else {
                addLogEntry(`Log WebSocket closed unexpectedly. ${reason}. Attempting to reconnect...`, 'warning');
                logWebSocketReconnectAttempts++;
                // Exponential backoff with a cap
                const delay = Math.min(30000, LOG_WS_RECONNECT_BASE_DELAY * Math.pow(2, logWebSocketReconnectAttempts -1));
                setTimeout(connectLogWebSocket, delay);
            }
            logWebSocket = null; // Clear the instance for the next connection attempt
        };
    }

    // -----------------------------------------------------------------------------
    // IV. API COMMUNICATION & DATA HANDLING
    // -----------------------------------------------------------------------------

    /**
     * Fetches initial configuration (like API keys) from the backend.
     */
    async function fetchInitialConfig() {
        try {
            const response = await fetch('/api/initial_config');
            if (!response.ok) {
                const errorText = await response.text();
                throw new Error(`Failed to load initial config: ${response.status} ${errorText}`);
            }
            const config = await response.json();
            if (apiKeyInput && config.api_key !== undefined) apiKeyInput.value = config.api_key;
            if (secretKeyInput && config.secret_key !== undefined) secretKeyInput.value = config.secret_key;
            addLogEntry('Initial configuration (API keys) loaded.', 'info');
        } catch (error) {
            console.error('Error fetching initial configuration:', error);
            addLogEntry(error.message, 'error');
        }
    }

    /**
     * Periodically called to update UI metrics (PnL, Balances, Positions).
     */
    async function callTimedApiFunction() {
        try {
            const response = await fetch('/update_ui_metrics');
            if (!response.ok) {
                const errorData = await response.json().catch(() => ({ detail: `Server error ${response.status} while fetching UI metrics.` }));
                throw new Error(`UI metrics update failed: ${errorData.detail || response.statusText}`);
            }
            const data = await response.json();

            if (data.pnl) updatePnLDisplay(data.pnl.today_pnl, data.pnl.unrealized_pnl);
            if (data.balance) updateBalanceDisplay(data.balance.totalMarginBalance, data.balance.availableBalance);
            if (data.positions !== undefined) updatePositionsCountDisplay(data.positions_count);
            if (data.positions !== undefined) updatePositionsDisplay(data.positions)
        } catch (error) {
            console.error('Error during timed API call for UI metrics:', error);
            addLogEntry(error.message, 'error');
        }
    }

    /**
     * A robust, self-scheduling loop to update UI metrics.
     * This prevents request stacking on slow networks.
     */
    async function timedMetricsLoop() {
        const UI_UPDATE_INTERVAL_MS = 5000; // Update every 5 seconds. Change this value as needed.
        
        try {
            // Wait for the current update to finish.
            await callTimedApiFunction();
        } catch (error) {
            // The error is already logged inside callTimedApiFunction, so we just log it here for loop context.
            console.error("Error in timed metrics loop. Scheduling next run anyway.", error);
        } finally {
            // ALWAYS schedule the next run, even if the last one failed.
            setTimeout(timedMetricsLoop, UI_UPDATE_INTERVAL_MS);
        }
    }

    /**
     * Checks the current time and triggers `callTimedApiFunction` at specific intervals.
     */ 
    function checkTimeAndCallApi() {
        const now = new Date();
        const seconds = now.getSeconds();

        // Example: Call at the start of every minute (00 seconds)
        if (seconds === 0 && !hasCalledApiAt0Seconds) {
            callTimedApiFunction();
            hasCalledApiAt0Seconds = true;
        } else if (seconds !== 0) {
            hasCalledApiAt0Seconds = false; // Reset flag
        }
    }

    // -----------------------------------------------------------------------------
    // V. UI UPDATE FUNCTIONS
    // -----------------------------------------------------------------------------

    function updateTime() {
        const now = new Date();
        const dateString = now.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' });
        const timeString = now.toLocaleTimeString('en-US', { hour12: false });
        if (currentDateTimeSpan) currentDateTimeSpan.textContent = `${dateString.replace(/\//g, '/')} ${timeString}`;
    }

    function updatePnLDisplay(todayPnl, unrealizedPnl) {
        const pnlElement = document.getElementById('realized_pnl_amount');
        const unrealizedPnlElement = document.getElementById('unrealized_pnl_amount');

        function setPnl(element, value, isUnrealized = false) {
            if (!element) return;
            const numValue = parseFloat(value);
            element.textContent = `$${isNaN(numValue) ? '0.00' : Math.abs(numValue).toFixed(2)}`;
            element.classList.remove('pnl-positive', 'pnl-negative');
            if (numValue > 0) element.classList.add('pnl-positive');
            else if (numValue < 0) element.classList.add('pnl-negative');
        }
        setPnl(pnlElement, todayPnl);
        setPnl(unrealizedPnlElement, unrealizedPnl, true);
    }

    function updateBalanceDisplay(totalBalance, availableBalance) {
        const totalElement = document.getElementById('total_balance_amount');
        const availableElement = document.getElementById('available_balance_amount');
        if (totalElement) totalElement.textContent = `$${parseFloat(totalBalance || 0).toFixed(2)}`;
        if (availableElement) availableElement.textContent = `$${parseFloat(availableBalance || 0).toFixed(2)}`;
    }

    function updatePositionsCountDisplay(positionsCount) {
        if (openPositionsCountSpan) {
            const count = parseInt(positionsCount, 10);
            openPositionsCountSpan.textContent = `Open Positions: ${isNaN(count) ? 0 : count}`;
        }
    }

    function updatePositionsDisplay(positions) {
        const positionsTableBody = document.querySelector('#positions-content tbody');
        const noDataPlaceholder = document.querySelector('#positions-content .no-data-placeholder');

        try {
            // Clear existing table rows
            positionsTableBody.innerHTML = '';

            if (!positions || positions.length === 0) {
                // Show the "No open positions" placeholder
                noDataPlaceholder.style.display = 'block';
            } else {
                // Hide the placeholder
                noDataPlaceholder.style.display = 'none';

                // Populate the table with new data
                positions.forEach(position => {
                    const row = positionsTableBody.insertRow();

                    // Add cells for each column based on your HTML structure and the desired order:
                    // Symbol > Trade Type > Leverage > Position Size > Margin / Type > PNL / ROI% > Entry Price > Take Profit > Stop Loss > Liquidation Price > Trade Time > Delete Icon

                    // 1. Symbol
                    const symbolCell = row.insertCell();
                    symbolCell.textContent = position.symbol;
                    symbolCell.classList.add('bold-text');

                    // 2. Trade Type (Long/Short)
                    const tradeTypeCell = row.insertCell();
                    tradeTypeCell.textContent = position.positionSide;
                    tradeTypeCell.classList.add(position.positionSide === 'LONG' ? 'action-close-long' : 'action-close-short'); // Add class for styling

                    // 3. Leverage
                    row.insertCell().textContent = `${position.leverage}x`;

                    // 4. Position Size (example formatting, adjust based on your data)
                    const baseAsset = position.symbol.replace('USDT', ''); // Simple way to get base asset
                    row.insertCell().textContent = `${parseFloat(position.positionAmt).toFixed(2)} ${baseAsset}`;

                    // 5. Margin / Type (assuming isolatedWallet exists for isolated margin)
                    const marginValue = parseFloat(position.isolatedWallet).toFixed(2) + ' USDT';
                    row.insertCell().textContent = `${marginValue} ${position.marginType}`;

                    // 6. PNL / ROI%
                    const pnlCell = row.insertCell();
                    const unrealizedProfit = parseFloat(position.unRealizedProfit);
                    const entryPrice = parseFloat(position.entryPrice);
                    const markPrice = parseFloat(position.markPrice);
                    const positionAmt = parseFloat(position.positionAmt);

                    let roi = 0;
                    if (position.isolatedWallet && parseFloat(position.isolatedWallet) > 0) {
                         // ROI based on isolated margin
                         roi = (unrealizedProfit / parseFloat(position.isolatedWallet)) * 100;
                    } else if (entryPrice !== 0 && markPrice && positionAmt !== 0) {
                         // Alternative ROI calculation based on price change and leverage
                        const priceChange = markPrice - entryPrice;
                         const percentageChange = (priceChange / entryPrice) * 100;
                         roi = percentageChange * parseFloat(position.leverage);
                        if (position.positionSide === 'SHORT') {
                             roi = -roi; // Reverse ROI for short positions
                        }
                    }

                    pnlCell.textContent = `${unrealizedProfit >= 0 ? '+' : ''}${unrealizedProfit.toFixed(2)} USDT (${roi.toFixed(2)}%)`;
                    pnlCell.classList.remove('pnl-positive', 'pnl-negative');
                    if (unrealizedProfit > 0) pnlCell.classList.add('pnl-positive');
                    else if (unrealizedProfit < 0) pnlCell.classList.add('pnl-negative');

                    // 6.5 Mark Price
                    row.insertCell().textContent = parseFloat(position.markPrice).toFixed(4)

                    // 7. Entry Price
                    row.insertCell().textContent = parseFloat(position.entryPrice).toFixed(4);

                    // 8. Take Profit
                    row.insertCell().textContent = position.takeProfitPrice ? parseFloat(position.takeProfitPrice).toFixed(4) : 'N/A';

                    // 9. Stop Loss
                    row.insertCell().textContent = position.stopLossPrice ? parseFloat(position.stopLossPrice).toFixed(4) : 'N/A';

                    // 10. Liquidation Price
                    row.insertCell().textContent = parseFloat(position.liquidationPrice).toFixed(4);

                    // 11. Trade Time (assuming position.updateTime is a timestamp in ms)
                    const tradeTime = position.openTime; 
                    row.insertCell().textContent = tradeTime;
                    
                    // 12. Delete icon (This column is in your HTML header and image, keeping it last)
                    const deleteCell = row.insertCell();
                    deleteCell.innerHTML = '<button class="icon-button delete-btn" title="Delete Position">&#128465;</button>';
                    // Add event listener to the delete button if needed
                    // deleteCell.querySelector('.delete-btn').addEventListener('click', () => handleDeletePosition(position.symbol, position.positionSide));
                });
            }

        } catch (error) {
            console.error('Error updating positions table:', error);
            // Optionally display an error message in the UI
            if (noDataPlaceholder) {
                noDataPlaceholder.textContent = `Error loading positions: ${error.message}`;
                noDataPlaceholder.style.display = 'block';
            }
        }
    }

    function addLogEntry(message, type = 'info', actionText = null) {
        if (!activityListUl) return;
        const li = document.createElement('li');
        const logItemDiv = document.createElement('div');
        logItemDiv.className = 'log-item';

        const iconSpan = document.createElement('span');
        const lowerType = type.toLowerCase();
        iconSpan.className = `log-icon ${lowerType}`;

        let iconHTML = 'ⓘ'; // Default: Info
        if (lowerType === 'warning' || lowerType === 'important') iconHTML = '⚠'; // Warning
        else if (lowerType === 'error' || lowerType === 'critical') iconHTML = '❌'; // Error
        else if (lowerType === 'debug') iconHTML = ''; // Bug icon for debug
        iconSpan.innerHTML = iconHTML;

        const messageSpan = document.createElement('span');
        messageSpan.className = 'log-message';
        messageSpan.textContent = message;

        logItemDiv.appendChild(iconSpan);
        logItemDiv.appendChild(messageSpan);

        if (actionText) {
            const actionLink = document.createElement('a');
            actionLink.href = '#';
            actionLink.className = `log-action ${lowerType}`;
            actionLink.textContent = actionText.toUpperCase();
            actionLink.onclick = (e) => { e.preventDefault(); console.log(`Log action "${actionText}" for "${message}" clicked.`);};
            logItemDiv.appendChild(actionLink);
        }

        const timestampSpan = document.createElement('span');
        timestampSpan.className = 'log-timestamp';
        timestampSpan.textContent = new Date().toLocaleString('en-CA', { hour12: false }).replace(',', '');

        li.appendChild(logItemDiv);
        li.appendChild(timestampSpan);

        activityListUl.firstChild ? activityListUl.insertBefore(li, activityListUl.firstChild) : activityListUl.appendChild(li);
        while (activityListUl.children.length > 100) { // Keep max 100 log entries
            activityListUl.removeChild(activityListUl.lastChild);
        }
    }

    function addStrategyCard(strategyData) {
        if (!strategiesListContainer) return;
        const card = document.createElement('div');
        card.classList.add('strategy-card');
        card.setAttribute('data-strategy-id', strategyData.id);
        card.dataset.filePath = strategyData.filePath || ''; // Store file path if available

        const statusClass = strategyData.status.toLowerCase();
        const statusText = strategyData.status.charAt(0).toUpperCase() + strategyData.status.slice(1);
        const playIconHTML = '<span style="color: #28a745;">►</span>'; // Green Play
        const pauseIconHTML = '<span style="color: #007bff;">❚❚</span>'; // Blue Pause

        const isActive = strategyData.status === 'active';
        const toggleIconHTML = isActive ? pauseIconHTML : playIconHTML;
        const toggleIconTitle = isActive ? 'Pause Strategy' : 'Start Strategy';
        const toggleIconStateClass = isActive ? 'active-state' : 'paused-state';

        card.innerHTML = `
            <div class="strategy-card-top">
                <div class="strategy-card-top-left">
                    <h3>${strategyData.name}</h3>
                    <span class="strategy-asset">${strategyData.asset}</span>
                </div>
                <div class="strategy-card-top-right">
                    <span class="strategy-pnl ${parseFloat(strategyData.pnl) >= 0 ? 'pnl-positive' : 'pnl-negative'}">$${parseFloat(strategyData.pnl).toFixed(2)}</span>
                    <span class="strategy-last-trade" style="margin-top: 5px;">${strategyData.lastTrade}</span>
                </div>
            </div>
            <div class="strategy-card-bottom">
                <span class="strategy-status ${statusClass}">${statusText}</span>
                <div class="strategy-actions">
                    <button class="icon-button toggle-strategy-btn ${toggleIconStateClass}" title="${toggleIconTitle}">${toggleIconHTML}</button>
                    <button class="icon-button edit-strategy-btn" title="Edit Strategy">✎</button>
                    <button class="icon-button delete-strategy-btn" title="Delete Strategy">&#128465;</button>
                </div>
            </div>
        `;
        strategiesListContainer.appendChild(card);
        if (noStrategiesPlaceholder) noStrategiesPlaceholder.style.display = 'none';

        card.querySelector('.toggle-strategy-btn').addEventListener('click', () => toggleStrategyStatus(strategyData.id));
        card.querySelector('.edit-strategy-btn').addEventListener('click', () => editStrategy(strategyData.id));
        card.querySelector('.delete-strategy-btn').addEventListener('click', () => deleteStrategy(strategyData.id));
    }

    function toggleStrategyStatus(strategyId) {
        // Note: This is currently a client-side toggle.
        // For actual start/stop, backend API calls would be needed per strategy.
        const card = strategiesListContainer.querySelector(`.strategy-card[data-strategy-id="${strategyId}"]`);
        if (!card) return;
        const statusSpan = card.querySelector('.strategy-status');
        const toggleBtn = card.querySelector('.toggle-strategy-btn');
        const strategyName = card.querySelector('h3').textContent;
        const playIconHTML = '<span style="color: #28a745;">►</span>';
        const pauseIconHTML = '<span style="color: #007bff;">❚❚</span>';

        const isCurrentlyActive = toggleBtn.classList.contains('active-state');
        if (isCurrentlyActive) {
            statusSpan.textContent = 'Paused'; statusSpan.className = 'strategy-status paused';
            toggleBtn.innerHTML = playIconHTML; toggleBtn.title = 'Start Strategy';
            toggleBtn.classList.remove('active-state'); toggleBtn.classList.add('paused-state');
            addLogEntry(`Strategy "${strategyName}" (client-side) status changed to Paused.`, 'info');
        } else {
            statusSpan.textContent = 'Active'; statusSpan.className = 'strategy-status active';
            toggleBtn.innerHTML = pauseIconHTML; toggleBtn.title = 'Pause Strategy';
            toggleBtn.classList.remove('paused-state'); toggleBtn.classList.add('active-state');
            addLogEntry(`Strategy "${strategyName}" (client-side) status changed to Active.`, 'important');
        }
    }

    function editStrategy(strategyId) {
        const card = strategiesListContainer.querySelector(`.strategy-card[data-strategy-id="${strategyId}"]`);
        const strategyName = card.querySelector('h3').textContent;
        addLogEntry(`Edit action for strategy: ${strategyName}. (Feature not yet implemented)`, 'info');
        // Future: Open a modal to edit strategy parameters or code.
    }

    async function deleteStrategy(strategyId) {
        // Note: This is currently a client-side delete.
        // For actual deletion from backend, an API call would be needed.
        const card = strategiesListContainer.querySelector(`.strategy-card[data-strategy-id="${strategyId}"]`);
        if (card) {
            const strategyName = card.querySelector('h3').textContent;
            const filePath = card.dataset.filePath; // Get stored file path

            if (confirm(`Are you sure you want to delete strategy: "${strategyName}"? This will remove it from the UI.`)) {
                card.remove();
                addLogEntry(`Strategy "${strategyName}" removed from UI.`, 'warning');
                if (strategiesListContainer.children.length === 0 && noStrategiesPlaceholder) {
                    noStrategiesPlaceholder.style.display = 'block';
                }
                // TODO: Add backend call to delete strategy file if `filePath` is available and deletion is desired.
                // Example:
                // if (filePath) {
                //     try {
                //         const response = await fetch('/delete_strategy_from_list', {
                //             method: 'POST',
                //             headers: { 'Content-Type': 'application/json' },
                //             body: JSON.stringify({ filePath: filePath })
                //         });
                //         const result = await response.json();
                //         addLogEntry(result.message, response.ok ? 'info' : 'error');
                //     } catch (err) { addLogEntry(`Error deleting strategy from backend: ${err.message}`, 'error'); }
                // }
            }
        }
    }


    // -----------------------------------------------------------------------------
    // VI. EVENT LISTENERS SETUP
    // -----------------------------------------------------------------------------
    function setupEventListeners() {
        // Tab switching logic
        tabButtons.forEach(button => {
            button.addEventListener('click', () => {
                const tabsContainer = button.closest('.tabs');
                tabsContainer.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
                button.classList.add('active');
                const contentContainer = button.closest('.positions-orders-section'); // or other parent
                contentContainer.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));
                const targetContentId = button.getAttribute('data-tab');
                const targetContent = contentContainer.querySelector(`#${targetContentId}-content`);
                if (targetContent) targetContent.classList.add('active');
            });
        });

        // Download Log Button
        if (downloadLogBtn) {
            downloadLogBtn.addEventListener('click', () => {
                addLogEntry('Log download requested. (Feature not yet implemented)', 'info');
                // Future: Implement log download functionality.
            });
        }

        // Workspace Buttons
        if (saveWorkspaceBtn) saveWorkspaceBtn.addEventListener('click', saveWorkspace);
        if (resetWorkspaceBtn) resetWorkspaceBtn.addEventListener('click', resetWorkspace);

        // Refresh API / Connect to Broker Button
        if (refreshApiBtn) {
            refreshApiBtn.addEventListener('click', async () => {
                addLogEntry('Attempting to connect to brokerage...', 'info');
                refreshApiBtn.disabled = true;
                const currentOnlineStatusIndicator = document.querySelector('.online-status');

                try {
                    if (!apiKeyInput || !secretKeyInput) throw new Error("API key or Secret key input fields not found.");
                    const apiKey = apiKeyInput.value;
                    const secretKey = secretKeyInput.value;
                    if (!apiKey || !secretKey) {
                        addLogEntry('API Key and Secret Key are required.', 'warning');
                        return;
                    }

                    const response = await fetch('/account/connect', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ api_key: apiKey, secret_key: secretKey })
                    });

                    if (!response.ok) {
                        const errorData = await response.json().catch(() => ({ detail: `Server error ${response.status}` }));
                        throw new Error(`Broker connection failed: ${errorData.detail || response.statusText}`);
                    }
                    const result = await response.json();
                    addLogEntry(result.message || 'Broker connection successful.', 'important');
                    if (currentOnlineStatusIndicator) {
                        currentOnlineStatusIndicator.textContent = 'CONNECTED';
                        currentOnlineStatusIndicator.style.backgroundColor = 'var(--green-positive)';
                    }
                    await callTimedApiFunction(); // Fetch metrics after successful connection
                } catch (error) {
                    console.error('Error connecting to broker:', error);
                    addLogEntry(`Error connecting to broker: ${error.message}`, 'error');
                    if (currentOnlineStatusIndicator) {
                        currentOnlineStatusIndicator.textContent = 'OFFLINE (Error)';
                        currentOnlineStatusIndicator.style.backgroundColor = 'var(--red-negative)';
                    }
                } finally {
                    refreshApiBtn.disabled = false;
                }
            });
        }

        // Dashboard Online/Offline Toggle Button
        if (dashboardToggleBtn) {
            dashboardToggleBtn.addEventListener('click', async () => {
                const isCurrentlyPaused = dashboardToggleBtn.classList.contains('paused-state');
                dashboardToggleBtn.disabled = true;
                const playIconHTML = '<span style="color: #28a745;">►</span>';
                const pauseIconHTML = '<span style="color: #007bff;">❚❚</span>';

                if (onlineStatusSpan) {
                    onlineStatusSpan.textContent = isCurrentlyPaused ? 'CONNECTING...' : 'DISCONNECTING...';
                    onlineStatusSpan.style.backgroundColor = 'var(--yellow-warning)';
                }

                try {
                    const endpoint = isCurrentlyPaused ? '/go_online' : '/go_offline';
                    const actionText = isCurrentlyPaused ? 'go online' : 'go offline';
                    addLogEntry(`Attempting to ${actionText}...`, 'info');

                    const response = await fetch(endpoint); // GET request
                    if (!response.ok) {
                        const errorData = await response.json().catch(() => ({ detail: `Server error ${response.status}` }));
                        throw new Error(`Failed to ${actionText}: ${errorData.detail || response.statusText}`);
                    }
                    const result = await response.json();
                    addLogEntry(result.message || `Successfully went ${isCurrentlyPaused ? 'online' : 'offline'}.`, 'important');

                    // Update UI on success
                    if (isCurrentlyPaused) { // Was paused, went online
                        if (onlineStatusSpan) { onlineStatusSpan.textContent = 'ONLINE'; onlineStatusSpan.style.backgroundColor = 'var(--green-positive)'; }
                        dashboardToggleBtn.classList.remove('paused-state'); dashboardToggleBtn.classList.add('active-state');
                        dashboardToggleBtn.innerHTML = pauseIconHTML; dashboardToggleBtn.title = 'Stop Trading';
                    } else { // Was active, went offline
                        if (onlineStatusSpan) { onlineStatusSpan.textContent = 'OFFLINE'; onlineStatusSpan.style.backgroundColor = 'var(--red-negative)'; }
                        dashboardToggleBtn.classList.remove('active-state'); dashboardToggleBtn.classList.add('paused-state');
                        dashboardToggleBtn.innerHTML = playIconHTML; dashboardToggleBtn.title = 'Start Trading';
                    }
                } catch (error) {
                    console.error(`Error toggling status to ${isCurrentlyPaused ? 'online' : 'offline'}:`, error);
                    addLogEntry(`Error: ${error.message}`, 'error');
                    // Revert UI to previous state on error
                    if (isCurrentlyPaused) { // Failed to go online
                        if (onlineStatusSpan) { onlineStatusSpan.textContent = 'OFFLINE (Error)'; onlineStatusSpan.style.backgroundColor = 'var(--red-negative)';}
                    } else { // Failed to go offline
                        if (onlineStatusSpan) { onlineStatusSpan.textContent = 'ONLINE (Error)'; onlineStatusSpan.style.backgroundColor = 'var(--yellow-warning)';}
                    }
                } finally {
                    dashboardToggleBtn.disabled = false;
                }
            });
        }

        // Add Strategy Button (triggers file input)
        if (addStrategyBtn) {
            addStrategyBtn.addEventListener('click', () => {
                fileInput.click();
            });
        }

        // File Input Change (handles selected strategy files)
        fileInput.addEventListener('change', async (event) => {
            const files = event.target.files;
            if (files.length > 0) {
                addLogEntry(`Processing ${files.length} strategy file(s)...`, 'info');
                for (const file of Array.from(files)) { // Use for...of for async/await within loop
                    const reader = new FileReader();
                    // Wrap reader.onload in a Promise to handle it asynchronously
                    await new Promise((resolve, reject) => {
                        reader.onload = async (e) => {
                            try {
                                const fileContent = e.target.result;
                                const classMatch = fileContent.match(/class\s+([A-Za-z0-9_]+)\s*\(\s*BaseStrategy\s*\)/);
                                const symbolMatch = fileContent.match(/self\.symbol\s*=\s*['"]([^'"]+)['"]/);
                                const timeframeMatch = fileContent.match(/self\.timeframe\s*=\s*['"]([^'"]+)['"]/);

                                const strategyName = classMatch ? classMatch[1] : file.name.replace(/\.py$/, '');
                                const asset = symbolMatch ? symbolMatch[1] : 'Unknown Asset';
                                const timeframe = timeframeMatch ? timeframeMatch[1] : '';
                                const assetDisplay = timeframe ? `${asset} | ${timeframe}` : asset;

                                strategyIdCounter++;
                                const newStrategyData = {
                                    id: `strategy-${strategyIdCounter}`, name: strategyName, asset: assetDisplay,
                                    status: 'paused', pnl: 0, lastTrade: 'N/A', filePath: '' // filePath will be updated from backend
                                };

                                // Send to backend first to get the saved path
                                const strategyPayload = { fileName: file.name, fileContent: fileContent };
                                const response = await fetch('/add_strategy_to_list', {
                                    method: 'POST',
                                    headers: { 'Content-Type': 'application/json' },
                                    body: JSON.stringify(strategyPayload)
                                });
                                if (!response.ok) {
                                    const errorData = await response.json().catch(() => ({ detail: `Server error ${response.status}` }));
                                    throw new Error(`Failed to add strategy "${file.name}" to backend: ${errorData.detail || response.statusText}`);
                                }
                                const result = await response.json();
                                addLogEntry(result.message || `Strategy "${file.name}" processed by backend.`, 'info');
                                if (result.saved_file_path) newStrategyData.filePath = result.saved_file_path;

                                addStrategyCard(newStrategyData); // Add card after backend confirmation & path
                                resolve();
                            } catch (error) {
                                console.error('Error processing strategy file:', file.name, error);
                                addLogEntry(`Error processing ${file.name}: ${error.message}`, 'error');
                                reject(error); // Propagate error to stop further processing if desired, or just resolve
                            }
                        };
                        reader.onerror = (error) => {
                            addLogEntry(`Error reading file ${file.name}.`, 'error');
                            reject(error);
                        };
                        reader.readAsText(file);
                    });
                }
            }
            event.target.value = ''; // Clear file input for next selection
        });
    }


    // -----------------------------------------------------------------------------
    // VII. WORKSPACE & LAYOUT MANAGEMENT
    // -----------------------------------------------------------------------------
    function getElementStyle(element, property) { return element.style[property] || window.getComputedStyle(element)[property]; }
    function saveWorkspace() { /* ... (Your existing saveWorkspace logic - seems fine) ... */
        if (!leftPanel || !middlePanel || !rightPanel || !mainContentArea || !bottomPanel) return;
        const settings = {
            leftPanelFlexBasis: getElementStyle(leftPanel, 'flexBasis'),
            middlePanelFlexBasis: getElementStyle(middlePanel, 'flexBasis'),
            rightPanelFlexBasis: getElementStyle(rightPanel, 'flexBasis'),
            mainContentAreaFlexBasis: getElementStyle(mainContentArea, 'flexBasis'),
            bottomPanelFlexBasis: getElementStyle(bottomPanel, 'flexBasis'),
        };
        try {
            localStorage.setItem(WORKSPACE_STORAGE_KEY, JSON.stringify(settings));
            addLogEntry('Workspace layout saved.', 'info');
            if (saveWorkspaceBtn) { saveWorkspaceBtn.classList.add('saved-indicator'); setTimeout(() => saveWorkspaceBtn.classList.remove('saved-indicator'), 1500); }
        } catch (error) { addLogEntry('Failed to save workspace.', 'error'); }
    }
    function loadWorkspace() { /* ... (Your existing loadWorkspace logic - seems fine) ... */
        try {
            const savedSettingsJSON = localStorage.getItem(WORKSPACE_STORAGE_KEY);
            if (savedSettingsJSON) {
                const settings = JSON.parse(savedSettingsJSON);
                if (settings.leftPanelFlexBasis && leftPanel) leftPanel.style.flexBasis = settings.leftPanelFlexBasis;
                if (settings.middlePanelFlexBasis && middlePanel) middlePanel.style.flexBasis = settings.middlePanelFlexBasis;
                if (settings.rightPanelFlexBasis && rightPanel) rightPanel.style.flexBasis = settings.rightPanelFlexBasis;
                if (settings.mainContentAreaFlexBasis && mainContentArea) mainContentArea.style.flexBasis = settings.mainContentAreaFlexBasis;
                if (settings.bottomPanelFlexBasis && bottomPanel) bottomPanel.style.flexBasis = settings.bottomPanelFlexBasis;
                addLogEntry('Workspace layout loaded.', 'info');
            }
        } catch (error) { addLogEntry('Failed to load settings, resetting.', 'warning'); localStorage.removeItem(WORKSPACE_STORAGE_KEY); }
    }
    function resetWorkspace() { /* ... (Your existing resetWorkspace logic - seems fine) ... */
        try {
            localStorage.removeItem(WORKSPACE_STORAGE_KEY);
            if (leftPanel) leftPanel.style.flexBasis = ''; if (middlePanel) middlePanel.style.flexBasis = '';
            if (rightPanel) rightPanel.style.flexBasis = ''; if (mainContentArea) mainContentArea.style.flexBasis = '';
            if (bottomPanel) bottomPanel.style.flexBasis = '';
            addLogEntry('Workspace layout reset to default.', 'info');
        } catch (error) { addLogEntry('Error resetting workspace.', 'error'); }
    }
    function initVerticalResizers() { /* ... (Your existing vertical resizer logic - seems fine) ... */
        document.querySelectorAll('.main-content-panels .vertical-resizer').forEach(rsz=>{let pP=rsz.previousElementSibling,nP=rsz.nextElementSibling,iR,sX,iPW,iNW;if(!pP||!pP.classList.contains('panel')||!nP||!nP.classList.contains('panel'))return;rsz.onmousedown=e=>{e.preventDefault();iR=true;sX=e.clientX;iPW=pP.offsetWidth;iNW=nP.offsetWidth;rsz.classList.add('resizing');document.body.style.cursor='col-resize';document.onmousemove=hMM;document.onmouseup=hMU;};const hMM=e=>{if(!iR)return;const dX=e.clientX-sX;let nPW=iPW+dX,nNW=iNW-dX;const mPW=parseFloat(getComputedStyle(pP).minWidth),mNW=parseFloat(getComputedStyle(nP).minWidth);if(nPW<mPW){const df=mPW-nPW;nPW=mPW;nNW-=df;}if(nNW<mNW){const df=mNW-nNW;nNW=mNW;nPW-=df;}if(nPW<mPW)nPW=mPW;if(nNW<mNW)nNW=mNW;if(nPW+nNW<=iPW+iNW+5){if(nPW>=mPW&&nNW>=mNW){pP.style.flexBasis=`${nPW}px`;nP.style.flexBasis=`${nNW}px`;}}};const hMU=()=>{if(!iR)return;iR=false;rsz.classList.remove('resizing');document.body.style.cursor='';document.onmousemove=null;document.onmouseup=null;};});
    }
    function initHorizontalResizer() { /* ... (Your existing horizontal resizer logic - seems fine) ... */
        const rsz=document.getElementById('resizer-main-bottom');if(!rsz||!mainContentArea||!bottomPanel)return;let iR,sY,iMH,iBH;rsz.onmousedown=e=>{e.preventDefault();iR=true;sY=e.clientY;iMH=mainContentArea.offsetHeight;iBH=bottomPanel.offsetHeight;rsz.classList.add('resizing');document.body.style.cursor='row-resize';document.onmousemove=hMM;document.onmouseup=hMU;};const hMM=e=>{if(!iR)return;const dY=e.clientY-sY;let nMH=iMH+dY,nBH=iBH-dY;const mMHPx=parseFloat(getComputedStyle(mainContentArea).minHeight),mBHPx=parseFloat(getComputedStyle(bottomPanel).minHeight);if(nMH<mMHPx){const df=mMHPx-nMH;nMH=mMHPx;nBH-=df;}if(nBH<mBHPx){const df=mBHPx-nBH;nBH=mBHPx;nMH-=df;}if(nMH<mMHPx)nMH=mMHPx;if(nBH<mBHPx)nBH=mBHPx;if(nMH+nBH<=iMH+iBH+5){if(nMH>=mMHPx&&nBH>=mBHPx){mainContentArea.style.flexBasis=`${nMH}px`;bottomPanel.style.flexBasis=`${nBH}px`;}}};const hMU=()=>{if(!iR)return;iR=false;rsz.classList.remove('resizing');document.body.style.cursor='';document.onmousemove=null;document.onmouseup=null;};
    }

}); // End of DOMContentLoaded