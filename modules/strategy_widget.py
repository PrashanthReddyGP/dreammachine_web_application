import os
from importlib import resources
from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QLabel, QRadioButton, QPushButton
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QFont, QPixmap

class StrategyWidget:
    
    def __init__(self, parent):
        
        self.parent = parent
                
    def add_strategy_widget(self, strategy_file_path, symbol, timeframe):
        
        self.symbol = symbol
        self.timeframe = timeframe
        
        stratagyWidget, strategyLabel, strategySelection, strategyDelete = self.create_strategy_widget(strategy_file_path)
        
        self.parent.strategiesWidgetList.append((stratagyWidget, strategyLabel, strategySelection, strategyDelete))
        
        self.parent.ui.strategies_holder_widget.layout().insertWidget(self.parent.ui.strategies_holder_widget.layout().count(), stratagyWidget)
        
    def create_strategy_widget(self, strategy_file_path):
        
        if os.path.splitext(strategy_file_path)[1]:
            strategyName = os.path.splitext(os.path.basename(strategy_file_path))[0]  # Get file name without extension
        else:
            strategyName = strategy_file_path
        
        manager_Layout = self.parent.ui.strategies_holder_widget.layout()
        manager_Layout.setAlignment(Qt.AlignTop)  # Apply top vertical alignment to the layout
        
        self.strategyBase_Widget = QWidget(self.parent.ui.strategies_holder_widget)
        self.strategyBase_Widget.setObjectName(u"strategyBase_Widget")
        self.strategyBase_Widget.setMinimumSize(QSize(0, 75))
        self.strategyBase_Widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        
        self.strategyBaseWidget_Layout = QHBoxLayout(self.strategyBase_Widget)
        self.strategyBaseWidget_Layout.setObjectName(u"strategyBaseWidget_Layout")
        self.strategyBaseWidget_Layout.setContentsMargins(11, 11, 11, 11)
        self.strategyBaseWidget_Layout.setSpacing(0)
        
        self.labels_Widget = QWidget(self.strategyBase_Widget)
        self.labels_Widget.setObjectName(u"labels_Widget")
        
        self.labelsWidget_Layout = QVBoxLayout(self.labels_Widget)
        self.labelsWidget_Layout.setObjectName(u"labelsWidget_Layout")
        self.labelsWidget_Layout.setContentsMargins(11, 7, 11, 7)
        self.labelsWidget_Layout.setSpacing(7)
        
        self.strategyName_Label = QLabel(self.labels_Widget)
        self.strategyName_Label.setObjectName(u'strategyName_Label')
        self.strategyName_Label.setText(strategyName)
        nameFont = QFont("Segoe UI", 11)
        nameFont.setBold(True)
        self.strategyName_Label.setFont(nameFont)
        
        self.labelsWidget_Layout.addWidget(self.strategyName_Label)
        
        self.symbol_Label = QLabel(self.labels_Widget)
        self.symbol_Label.setObjectName(u'symbol_Label')
        self.symbol_Label.setStyleSheet(u"color: rgb(125, 125, 125);")
        
        symbol = f"{self.symbol[:-4]} / {self.symbol[-4:]}"
        
        self.symbol_Label.setText(f"{symbol}  |  {self.timeframe}") # Change this
        
        self.labelsWidget_Layout.addWidget(self.symbol_Label)
        
        self.strategyBaseWidget_Layout.addWidget(self.labels_Widget)
        
        self.strategyStatus_Label = QLabel(self.strategyBase_Widget)
        self.strategyStatus_Label.setObjectName(u"strategyStatus_Label")
        self.strategyStatus_Label.setText(u"active") # Change this
        self.strategyStatus_Label.setStyleSheet(u"color: rgb(0, 172, 0);")
        self.strategyStatus_Label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        statusFont = QFont("Segoe UI", 10)
        statusFont.setBold(True)
        self.strategyStatus_Label.setFont(statusFont)
        self.strategyStatus_Label.setIndent(20)
        
        self.strategyBaseWidget_Layout.addWidget(self.strategyStatus_Label)
        
        self.strategySelection_Button = QRadioButton(self.strategyBase_Widget)
        self.strategySelection_Button.setObjectName(u"strategySelection_Button")
        self.strategySelection_Button.setMinimumSize(QSize(30, 30))
        self.strategySelection_Button.setMaximumSize(QSize(30, 30))
        self.strategySelection_Button.setIconSize(QSize(20, 20))
        self.strategySelection_Button.setChecked(True)
        
        self.strategyBaseWidget_Layout.addWidget(self.strategySelection_Button)
        
        self.strategyEdit_Button = QPushButton(self.strategyBase_Widget)
        self.strategyEdit_Button.setObjectName(u"strategyEdit_Button")
        self.strategyEdit_Button.setMinimumSize(QSize(30, 30))
        self.strategyEdit_Button.setMaximumSize(QSize(30, 30))
        self.strategyEdit_Button.setFlat(True)
        
        try:
            with resources.open_binary("dreammachine.resources.icons", "edit.png") as f:
                # Read the binary data
                eicon_data = f.read()
                
            # Load the icon from binary data
            epixmap = QPixmap()
            epixmap.loadFromData(eicon_data)  # Load QPixmap from binary data
            eicon = QIcon(epixmap)

            self.strategyEdit_Button.setIcon(eicon)
        except FileNotFoundError:
            print(f"Icon 'edit.png' not found in resources.")
        except Exception as e:
            print(f"Error loading icon 'edit.png': {str(e)}")
        
        self.strategyEdit_Button.setIconSize(QSize(20, 20))
        
        # self.strategy_Delete_Button.setText("X")
        # self.strategy_Delete_Button.setFixedSize(QSize(25, 25))  # Adjust size if needed
        
        self.strategyBaseWidget_Layout.addWidget(self.strategyEdit_Button)
        
        self.strategyDelete_Button = QPushButton(self.strategyBase_Widget)
        self.strategyDelete_Button.setObjectName(u"strategyDelete_Button")
        self.strategyDelete_Button.setMinimumSize(QSize(30, 30))
        self.strategyDelete_Button.setMaximumSize(QSize(30, 30))
        self.strategyDelete_Button.setFlat(True)
        
        try:
            with resources.open_binary("dreammachine.resources.icons", "bin.png") as f:
                # Read the binary data
                dicon_data = f.read()
                
            # Load the icon from binary data
            dpixmap = QPixmap()
            dpixmap.loadFromData(dicon_data)  # Load QPixmap from binary data
            dicon = QIcon(dpixmap)

            self.strategyDelete_Button.setIcon(dicon)
        except FileNotFoundError:
            print(f"Icon 'bin.png' not found in resources.")
        except Exception as e:
            print(f"Error loading icon 'bin.png': {str(e)}")
        
        self.strategyDelete_Button.setIconSize(QSize(15, 15))
        
        # self.strategy_Delete_Button.setText("X")
        # self.strategy_Delete_Button.setFixedSize(QSize(25, 25))  # Adjust size if needed
        
        self.strategyBaseWidget_Layout.addWidget(self.strategyDelete_Button)
        
        self.strategyDelete_Button.clicked.connect(lambda checked, currentWidget=self.strategyBase_Widget: self.remove_strategy_widget(currentWidget, strategy_file_path))
        
        # manager_Layout.addWidget(self.strategy_Widget)
        
        return self.strategyBase_Widget, self.strategyName_Label, self.strategySelection_Button, self.strategyDelete_Button
    
    def remove_strategy_widget(self, currentWidget, strategy_file_path):
        
        # Safely remove and delete the widget
        for stratagyWidget, strategyLabel, strategySelection, strategyDelete in self.parent.strategiesWidgetList:
            
            if stratagyWidget == currentWidget:
                
                # Remove the widget from the layout and delete it
                self.parent.ui.strategies_holder_widget.layout().removeWidget(stratagyWidget)
                stratagyWidget.deleteLater()
                self.parent.strategiesWidgetList.remove((stratagyWidget, strategyLabel, strategySelection, strategyDelete))  # Remove it from our tracking list
                self.parent.strategies_filepaths.remove(strategy_file_path)