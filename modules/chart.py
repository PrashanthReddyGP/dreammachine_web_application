from PySide6.QtWebEngineWidgets import QWebEngineView

class Chart:
    
    def __init__(self, parent):
        
        self.parent = parent
    
    def display_candlestick_chart(self, df, symbol, attempt):
        
        # print(attempt)
        
        # df = df.copy()
        
        # # Prepare the data as before
        # df['timestamp'] = pd.to_datetime(df['timestamp'])
        # df['timestamp'] = df['timestamp'].dt.strftime('%Y-%m-%d %H:%M')
        # df = df[['timestamp', 'open', 'high', 'low', 'close', 'volume']].copy()
        # df.rename(columns={'timestamp': 'date'}, inplace=True)
        # df = df.astype({'open': float, 'high': float, 'low': float, 'close': float, 'volume': float})
        
        # # Convert DataFrame to JavaScript-friendly format
        # chart_data = df.to_dict(orient='records')
        
        # for data_point in chart_data:
        #     # Convert datetime string to timestamp (Unix time)
        #     data_point['time'] = int(pd.to_datetime(data_point['date']).timestamp())  # Keep the timestamp in seconds
        
        if attempt == 1:
            self.loadChart(df, symbol)
        
        # if attempt == 1:
        #     self.webview = self.loadChart(chart_data, symbol)
        # elif attempt == 2:
        #     self.updateChart(chart_data, self.webview)
        
    def loadChart(self, chart_data, symbol):
        
        # html_content = f"""
        # <!DOCTYPE html>
        
        # <html lang="en">
        
        # <head>
        
        #     <meta charset="UTF-8">
        #     <meta name="viewport" content="width=device-width, initial-scale=1.0">
        
        #     <title>Candlestick Chart</title>
        
        #     <!-- Correctly loading the external Lightweight Charts library -->
        
        #     <script src="https://cdn.jsdelivr.net/npm/lightweight-charts@3.6.0/dist/lightweight-charts.standalone.production.js"></script>
        
        #     <style>
        #         html, body {{
        #             margin: 0;
        #             padding: 0;
        #             height: 100%;
        #             width: 100%;
        #             background-color: #131722;  /* Match background color with the chart's */
        #             overflow: hidden;  /* Prevent scrollbars */
        #         }}
                
        #         #chart {{
        #             width: 100%;
        #             height: 100%;
        #         }}
        #     </style>
        
        # </head>
        
        # <body>
        
        #     <div id="chart"></div>
            
        #     <script>
                
        #         let candlestickSeries;
        #         let chart;
                
        #         // Ensure the chart is created after the script is loaded
        #         window.onload = function () {{
                    
        #             const chartData = {chart_data};  // Embed data from the DataFrame
                    
        #             chart = LightweightCharts.createChart(document.getElementById('chart'), {{
                        
        #                 width: document.getElementById('chart').clientWidth,
        #                 height: document.getElementById('chart').clientHeight,
        #                 layout: {{
        #                     backgroundColor: '#131722',
        #                     textColor: '#d1d4dc'
        #                 }},
        #                 grid: {{
        #                     vertLines: {{ color: '#2B2B43' }},
        #                     horzLines: {{ color: '#2B2B43' }}
        #                 }},
        #                 priceScale: {{
        #                     borderVisible: false,  // Hide border to prevent overflow
        #                     scaleMargins: {{
        #                         top: 0.1,
        #                         bottom: 0.1
        #                     }}  // Add margins to fit within the widget
        #                 }},
        #                 timeScale: {{
        #                     borderVisible: false,  // Hide border to prevent overflow
        #                     rightOffset: 12,  // Adds space to the right to fit the time labels
        #                     fixLeftEdge: true,  // Prevents left side from cutting off labels
        #                     timeVisible: true,                 // Show hours and minutes
        #                     secondsVisible: false,             // Hide seconds (optional, since candlesticks are minute-based)
        #                 }},
        #                 crosshair: {{
        #                     vertLine: {{ color: '#758696', width: 1 }},
        #                     horzLine: {{ color: '#758696', width: 1 }},
        #                     mode: LightweightCharts.CrosshairMode.Normal
        #                 }},
        #                 watermark: {{
        #                     visible: true,
        #                     fontSize: 30,
        #                     color: 'rgba(255, 255, 255, 0.1)',
        #                     text: '{symbol}',
        #                     horzAlign: 'center',
        #                     vertAlign: 'center',
        #                 }}
        #             }});
                    
        #             candlestickSeries = chart.addCandlestickSeries(); // Assign the series to the globally declared variable
        #             candlestickSeries.setData(chartData);
                    
        #             window.onresize = function() {{
        #                 chart.resize(document.getElementById('chart').clientWidth, document.getElementById('chart').clientHeight);
        #             }};
        #         }};
        #     </script>
        # </body>
        # </html>
        # """
        
        # Embed the TradingView Widget code into the webview
        widget_code = f"""
        <div class="tradingview-widget-container" style="height:100%;width:100%; margin:0; padding:0; background-color:#131722;">
            <div class="tradingview-widget-container__widget" style="height:100%;width:100%; margin:0; padding:0;"></div>
            
            <style>
                html, body {{
                    margin: 0;
                    padding: 0;
                    height: 100%;
                    width: 100%;
                    background-color: #131722;  /* Match background color with the chart's */
                    overflow: hidden;  /* Prevent scrollbars */
                }}

                .tradingview-widget-container {{
                    box-sizing: border-box;  /* Ensure padding/margin don't add to the element's width/height */
                    border: none;  /* Remove any border */
                }}

                .tradingview-widget-container__widget {{
                    height: 100%;
                    width: 100%;
                    margin: 0;
                    padding: 0;
                    border: none;  /* Remove any internal border */
                }}
            </style>

            <script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js" async>
            {{
                "autosize": true,
                "symbol": "BINANCE:{symbol}",
                "interval": "1",
                "timezone": "America/Vancouver",
                "theme": "dark",
                "style": "1",
                "locale": "en",
                "hide_side_toolbar": false,
                "allow_symbol_change": true,
                "calendar": false,
                "support_host": "https://www.tradingview.com"
            }}
            </script>
        </div>
        """
        # # Save Plotly figure as HTML, including custom CSS and Plotly JS
        # file_path = os.path.join(os.getcwd(), 'bot_chart.html')
        # with open(file_path, 'w', encoding='utf-8') as f:
        #     f.write(html_content)
        # webview.setHtml(open(file_path).read())
        
        # Display Plotly chart in QWebEngineView
        webview = QWebEngineView()
        webview.setHtml(widget_code)

        # Clear the layout and add the Plotly chart
        layout = self.parent.ui.chart_widget.layout()  # Get the layout of the Ohlcv_Chart_Group
        
        for i in reversed(range(layout.count())):  # Clear existing widgets in the layout
            layout.itemAt(i).widget().deleteLater()
        
        layout.addWidget(webview)  # Add the webview with the Plotly chart
        
        return webview
    
    def updateChart(self, chart_data, webview):
        # Get the last candlestick data point in the correct format
        last_candle = chart_data[-1]  # The most recent candlestick data point
        
        # Format the last candlestick data point as JSON
        js_code = f"""
        const lastCandle = {{
            time: {last_candle['time']},
            open: {last_candle['open']},
            high: {last_candle['high']},
            low: {last_candle['low']},
            close: {last_candle['close']}
        }};
        
        candlestickSeries.update(lastCandle);  // Update the candlestick series with new data
        chart.redraw();  // Redraw the chart to reflect the changes
        """
        
        # print(f'Last Candle Time: {last_candle['time']}, Last Candle Close: {last_candle['close']}')
        
        # Run the JavaScript code to update the chart with the last candle
        webview.page().runJavaScript(js_code)
    
