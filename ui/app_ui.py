# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'form.ui'
##
## Created by: Qt User Interface Compiler version 6.8.2
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (QCoreApplication, QDate, QDateTime, QLocale,
    QMetaObject, QObject, QPoint, QRect,
    QSize, QTime, QUrl, Qt)
from PySide6.QtGui import (QBrush, QColor, QConicalGradient, QCursor,
    QFont, QFontDatabase, QGradient, QIcon,
    QImage, QKeySequence, QLinearGradient, QPainter,
    QPalette, QPixmap, QRadialGradient, QTransform)
from PySide6.QtWidgets import (QApplication, QFrame, QGridLayout, QHBoxLayout,
    QLabel, QLineEdit, QMainWindow, QPushButton,
    QRadioButton, QScrollArea, QSizePolicy, QSpacerItem,
    QTabWidget, QVBoxLayout, QWidget)

class Ui_dreammachine(object):
    def setupUi(self, dreammachine):
        if not dreammachine.objectName():
            dreammachine.setObjectName(u"dreammachine")
        dreammachine.resize(1860, 1034)
        dreammachine.setStyleSheet(u"background-color: rgb(29, 29, 29);")
        self.central_widget = QWidget(dreammachine)
        self.central_widget.setObjectName(u"central_widget")
        self.verticalLayout = QVBoxLayout(self.central_widget)
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setObjectName(u"verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.menu_widget = QWidget(self.central_widget)
        self.menu_widget.setObjectName(u"menu_widget")
        self.menu_widget.setMinimumSize(QSize(0, 40))
        self.menu_widget.setMaximumSize(QSize(16777215, 40))
        self.menu_widget.setMouseTracking(True)
        self.menu_widget.setStyleSheet(u"background-color: rgb(30, 30, 30);")
        self.horizontalLayout_3 = QHBoxLayout(self.menu_widget)
        self.horizontalLayout_3.setSpacing(0)
        self.horizontalLayout_3.setObjectName(u"horizontalLayout_3")
        self.horizontalLayout_3.setContentsMargins(10, 0, 0, 0)
        self.app_icon_button = QPushButton(self.menu_widget)
        self.app_icon_button.setObjectName(u"app_icon_button")
        self.app_icon_button.setMinimumSize(QSize(40, 40))
        self.app_icon_button.setMaximumSize(QSize(40, 40))
        self.app_icon_button.setStyleSheet(u"")
        icon = QIcon()
        icon.addFile(u"../../resources/icons/bot_icon.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.app_icon_button.setIcon(icon)
        self.app_icon_button.setIconSize(QSize(20, 20))
        self.app_icon_button.setAutoRepeat(False)
        self.app_icon_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.app_icon_button)

        self.label = QLabel(self.menu_widget)
        self.label.setObjectName(u"label")
        sizePolicy = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.label.sizePolicy().hasHeightForWidth())
        self.label.setSizePolicy(sizePolicy)
        font = QFont()
        font.setPointSize(11)
        font.setBold(True)
        self.label.setFont(font)
        self.label.setStyleSheet(u"padding-bottom: 2px;")
        self.label.setIndent(0)

        self.horizontalLayout_3.addWidget(self.label)

        self.horizontalSpacer_5 = QSpacerItem(10, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer_5)

        self.label_2 = QLabel(self.menu_widget)
        self.label_2.setObjectName(u"label_2")
        sizePolicy.setHeightForWidth(self.label_2.sizePolicy().hasHeightForWidth())
        self.label_2.setSizePolicy(sizePolicy)
        self.label_2.setMinimumSize(QSize(60, 16))
        self.label_2.setMaximumSize(QSize(60, 16))
        font1 = QFont()
        font1.setPointSize(6)
        font1.setBold(True)
        self.label_2.setFont(font1)
        self.label_2.setStyleSheet(u"background-color: rgb(0, 172, 0);\n"
"border-radius: 8px;")
        self.label_2.setScaledContents(False)
        self.label_2.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label_2.setIndent(0)

        self.horizontalLayout_3.addWidget(self.label_2)

        self.horizontalSpacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer)

        self.run_button = QPushButton(self.menu_widget)
        self.run_button.setObjectName(u"run_button")
        self.run_button.setMinimumSize(QSize(40, 40))
        self.run_button.setMaximumSize(QSize(40, 40))
        icon1 = QIcon()
        icon1.addFile(u"../../resources/icons/pause.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.run_button.setIcon(icon1)
        self.run_button.setIconSize(QSize(15, 15))
        self.run_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.run_button)

        self.settings_button = QPushButton(self.menu_widget)
        self.settings_button.setObjectName(u"settings_button")
        self.settings_button.setMinimumSize(QSize(40, 40))
        self.settings_button.setMaximumSize(QSize(40, 40))
        icon2 = QIcon()
        icon2.addFile(u"../../resources/icons/settings.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.settings_button.setIcon(icon2)
        self.settings_button.setIconSize(QSize(15, 15))
        self.settings_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.settings_button)

        self.horizontalSpacer_2 = QSpacerItem(10, 20, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_3.addItem(self.horizontalSpacer_2)

        self.minimize_button = QPushButton(self.menu_widget)
        self.minimize_button.setObjectName(u"minimize_button")
        self.minimize_button.setMinimumSize(QSize(40, 40))
        self.minimize_button.setMaximumSize(QSize(40, 40))
        icon3 = QIcon()
        icon3.addFile(u"../../resources/icons/minimize.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.minimize_button.setIcon(icon3)
        self.minimize_button.setIconSize(QSize(15, 15))
        self.minimize_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.minimize_button)

        self.maximize_button = QPushButton(self.menu_widget)
        self.maximize_button.setObjectName(u"maximize_button")
        self.maximize_button.setMinimumSize(QSize(40, 40))
        self.maximize_button.setMaximumSize(QSize(40, 40))
        icon4 = QIcon()
        icon4.addFile(u"../../resources/icons/maximize.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.maximize_button.setIcon(icon4)
        self.maximize_button.setIconSize(QSize(15, 15))
        self.maximize_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.maximize_button)

        self.close_button = QPushButton(self.menu_widget)
        self.close_button.setObjectName(u"close_button")
        self.close_button.setMinimumSize(QSize(40, 40))
        self.close_button.setMaximumSize(QSize(40, 40))
        icon5 = QIcon()
        icon5.addFile(u"../../resources/icons/close.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.close_button.setIcon(icon5)
        self.close_button.setIconSize(QSize(12, 12))
        self.close_button.setFlat(True)

        self.horizontalLayout_3.addWidget(self.close_button)


        self.verticalLayout.addWidget(self.menu_widget)

        self.line = QFrame(self.central_widget)
        self.line.setObjectName(u"line")
        self.line.setAutoFillBackground(False)
        self.line.setStyleSheet(u"color: rgb(84, 84, 84);")
        self.line.setFrameShadow(QFrame.Shadow.Plain)
        self.line.setLineWidth(1)
        self.line.setFrameShape(QFrame.Shape.HLine)

        self.verticalLayout.addWidget(self.line)

        self.home_widget = QWidget(self.central_widget)
        self.home_widget.setObjectName(u"home_widget")
        self.horizontalLayout = QHBoxLayout(self.home_widget)
        self.horizontalLayout.setObjectName(u"horizontalLayout")
        self.horizontalLayout.setContentsMargins(0, 0, 0, 0)
        self.h_leftbase_widget = QWidget(self.home_widget)
        self.h_leftbase_widget.setObjectName(u"h_leftbase_widget")
        sizePolicy1 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy1.setHorizontalStretch(7)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.h_leftbase_widget.sizePolicy().hasHeightForWidth())
        self.h_leftbase_widget.setSizePolicy(sizePolicy1)
        self.h_leftbase_widget.setMinimumSize(QSize(1300, 0))
        self.h_leftbase_widget.setMaximumSize(QSize(1500, 16777215))
        self.h_leftbase_widget.setStyleSheet(u"")
        self.verticalLayout_2 = QVBoxLayout(self.h_leftbase_widget)
        self.verticalLayout_2.setObjectName(u"verticalLayout_2")
        self.verticalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.h_upperbase_widget = QWidget(self.h_leftbase_widget)
        self.h_upperbase_widget.setObjectName(u"h_upperbase_widget")
        sizePolicy2 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy2.setHorizontalStretch(0)
        sizePolicy2.setVerticalStretch(6)
        sizePolicy2.setHeightForWidth(self.h_upperbase_widget.sizePolicy().hasHeightForWidth())
        self.h_upperbase_widget.setSizePolicy(sizePolicy2)
        self.h_upperbase_widget.setMaximumSize(QSize(16777215, 550))
        self.h_upperbase_widget.setStyleSheet(u"")
        self.horizontalLayout_2 = QHBoxLayout(self.h_upperbase_widget)
        self.horizontalLayout_2.setObjectName(u"horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.h_lb_leftbase_widget = QWidget(self.h_upperbase_widget)
        self.h_lb_leftbase_widget.setObjectName(u"h_lb_leftbase_widget")
        self.h_lb_leftbase_widget.setMinimumSize(QSize(700, 0))
        self.h_lb_leftbase_widget.setMaximumSize(QSize(750, 16777215))
        self.h_lb_leftbase_widget.setStyleSheet(u"background-color: rgb(38, 38, 38);")
        self.verticalLayout_3 = QVBoxLayout(self.h_lb_leftbase_widget)
        self.verticalLayout_3.setSpacing(0)
        self.verticalLayout_3.setObjectName(u"verticalLayout_3")
        self.verticalLayout_3.setContentsMargins(0, 0, 0, 10)
        self.h_lb_ub_lb_dashboard_widget = QWidget(self.h_lb_leftbase_widget)
        self.h_lb_ub_lb_dashboard_widget.setObjectName(u"h_lb_ub_lb_dashboard_widget")
        self.h_lb_ub_lb_dashboard_widget.setMinimumSize(QSize(0, 75))
        self.h_lb_ub_lb_dashboard_widget.setMaximumSize(QSize(16777215, 75))
        self.h_lb_ub_lb_dashboard_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.verticalLayout_4 = QVBoxLayout(self.h_lb_ub_lb_dashboard_widget)
        self.verticalLayout_4.setSpacing(0)
        self.verticalLayout_4.setObjectName(u"verticalLayout_4")
        self.verticalLayout_4.setContentsMargins(0, 11, 0, 11)
        self.dashboard_label = QLabel(self.h_lb_ub_lb_dashboard_widget)
        self.dashboard_label.setObjectName(u"dashboard_label")
        font2 = QFont()
        font2.setPointSize(20)
        font2.setBold(True)
        self.dashboard_label.setFont(font2)
        self.dashboard_label.setIndent(20)

        self.verticalLayout_4.addWidget(self.dashboard_label)

        self.account_overview_label = QLabel(self.h_lb_ub_lb_dashboard_widget)
        self.account_overview_label.setObjectName(u"account_overview_label")
        self.account_overview_label.setMinimumSize(QSize(0, 25))
        self.account_overview_label.setMaximumSize(QSize(16777215, 25))
        self.account_overview_label.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.account_overview_label.setIndent(20)

        self.verticalLayout_4.addWidget(self.account_overview_label)


        self.verticalLayout_3.addWidget(self.h_lb_ub_lb_dashboard_widget)

        self.dashboard_line = QFrame(self.h_lb_leftbase_widget)
        self.dashboard_line.setObjectName(u"dashboard_line")
        self.dashboard_line.setStyleSheet(u"color: rgb(84, 84, 84);")
        self.dashboard_line.setFrameShadow(QFrame.Shadow.Plain)
        self.dashboard_line.setLineWidth(1)
        self.dashboard_line.setMidLineWidth(0)
        self.dashboard_line.setFrameShape(QFrame.Shape.HLine)

        self.verticalLayout_3.addWidget(self.dashboard_line)

        self.api_cofiguration_label = QLabel(self.h_lb_leftbase_widget)
        self.api_cofiguration_label.setObjectName(u"api_cofiguration_label")
        self.api_cofiguration_label.setMaximumSize(QSize(16777215, 75))
        self.api_cofiguration_label.setFont(font2)
        self.api_cofiguration_label.setStyleSheet(u"")
        self.api_cofiguration_label.setIndent(40)

        self.verticalLayout_3.addWidget(self.api_cofiguration_label)

        self.h_lb_ub_lb_api_widget = QWidget(self.h_lb_leftbase_widget)
        self.h_lb_ub_lb_api_widget.setObjectName(u"h_lb_ub_lb_api_widget")
        self.h_lb_ub_lb_api_widget.setMinimumSize(QSize(0, 75))
        self.h_lb_ub_lb_api_widget.setMaximumSize(QSize(16777215, 75))
        self.verticalLayout_14 = QVBoxLayout(self.h_lb_ub_lb_api_widget)
        self.verticalLayout_14.setSpacing(5)
        self.verticalLayout_14.setObjectName(u"verticalLayout_14")
        self.verticalLayout_14.setContentsMargins(50, 0, 0, 20)
        self.api_key_label = QLabel(self.h_lb_ub_lb_api_widget)
        self.api_key_label.setObjectName(u"api_key_label")
        self.api_key_label.setMinimumSize(QSize(0, 25))
        self.api_key_label.setMaximumSize(QSize(16777215, 25))
        self.api_key_label.setIndent(0)

        self.verticalLayout_14.addWidget(self.api_key_label)

        self.widget = QWidget(self.h_lb_ub_lb_api_widget)
        self.widget.setObjectName(u"widget")
        self.widget.setMinimumSize(QSize(0, 30))
        self.widget.setMaximumSize(QSize(16777215, 30))
        self.horizontalLayout_5 = QHBoxLayout(self.widget)
        self.horizontalLayout_5.setSpacing(0)
        self.horizontalLayout_5.setObjectName(u"horizontalLayout_5")
        self.horizontalLayout_5.setContentsMargins(0, 0, 0, 0)
        self.api_key_input_lineedit = QLineEdit(self.widget)
        self.api_key_input_lineedit.setObjectName(u"api_key_input_lineedit")
        sizePolicy3 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Fixed)
        sizePolicy3.setHorizontalStretch(0)
        sizePolicy3.setVerticalStretch(0)
        sizePolicy3.setHeightForWidth(self.api_key_input_lineedit.sizePolicy().hasHeightForWidth())
        self.api_key_input_lineedit.setSizePolicy(sizePolicy3)
        self.api_key_input_lineedit.setMinimumSize(QSize(600, 30))
        self.api_key_input_lineedit.setMaximumSize(QSize(600, 30))
        self.api_key_input_lineedit.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.api_key_input_lineedit.setFrame(False)
        self.api_key_input_lineedit.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)

        self.horizontalLayout_5.addWidget(self.api_key_input_lineedit)

        self.horizontalSpacer_3 = QSpacerItem(5, 20, QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_5.addItem(self.horizontalSpacer_3)

        self.connect_button = QPushButton(self.widget)
        self.connect_button.setObjectName(u"connect_button")
        self.connect_button.setMinimumSize(QSize(30, 30))
        self.connect_button.setMaximumSize(QSize(30, 30))
        icon6 = QIcon()
        icon6.addFile(u"../../resources/icons/reload.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.connect_button.setIcon(icon6)
        self.connect_button.setIconSize(QSize(20, 20))
        self.connect_button.setFlat(True)

        self.horizontalLayout_5.addWidget(self.connect_button)

        self.horizontalSpacer_4 = QSpacerItem(5, 20, QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_5.addItem(self.horizontalSpacer_4)


        self.verticalLayout_14.addWidget(self.widget)


        self.verticalLayout_3.addWidget(self.h_lb_ub_lb_api_widget)

        self.h_lb_ub_lb_secret_widget = QWidget(self.h_lb_leftbase_widget)
        self.h_lb_ub_lb_secret_widget.setObjectName(u"h_lb_ub_lb_secret_widget")
        self.h_lb_ub_lb_secret_widget.setMaximumSize(QSize(16777215, 75))
        self.verticalLayout_15 = QVBoxLayout(self.h_lb_ub_lb_secret_widget)
        self.verticalLayout_15.setSpacing(5)
        self.verticalLayout_15.setObjectName(u"verticalLayout_15")
        self.verticalLayout_15.setContentsMargins(50, 0, 0, 20)
        self.secret_key_label = QLabel(self.h_lb_ub_lb_secret_widget)
        self.secret_key_label.setObjectName(u"secret_key_label")
        self.secret_key_label.setMaximumSize(QSize(16777215, 25))
        self.secret_key_label.setIndent(0)

        self.verticalLayout_15.addWidget(self.secret_key_label)

        self.secret_key_input_lineedit = QLineEdit(self.h_lb_ub_lb_secret_widget)
        self.secret_key_input_lineedit.setObjectName(u"secret_key_input_lineedit")
        sizePolicy3.setHeightForWidth(self.secret_key_input_lineedit.sizePolicy().hasHeightForWidth())
        self.secret_key_input_lineedit.setSizePolicy(sizePolicy3)
        self.secret_key_input_lineedit.setMinimumSize(QSize(600, 30))
        self.secret_key_input_lineedit.setMaximumSize(QSize(600, 30))
        self.secret_key_input_lineedit.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.secret_key_input_lineedit.setFrame(False)
        self.secret_key_input_lineedit.setEchoMode(QLineEdit.EchoMode.PasswordEchoOnEdit)

        self.verticalLayout_15.addWidget(self.secret_key_input_lineedit)


        self.verticalLayout_3.addWidget(self.h_lb_ub_lb_secret_widget)

        self.h_lb_ub_lb_accountoverview_widget = QWidget(self.h_lb_leftbase_widget)
        self.h_lb_ub_lb_accountoverview_widget.setObjectName(u"h_lb_ub_lb_accountoverview_widget")
        self.gridLayout = QGridLayout(self.h_lb_ub_lb_accountoverview_widget)
        self.gridLayout.setObjectName(u"gridLayout")
        self.gridLayout.setContentsMargins(20, 0, -1, -1)
        self.h_lb_ub_lb_ao_upperright_widget = QWidget(self.h_lb_ub_lb_accountoverview_widget)
        self.h_lb_ub_lb_ao_upperright_widget.setObjectName(u"h_lb_ub_lb_ao_upperright_widget")
        self.verticalLayout_7 = QVBoxLayout(self.h_lb_ub_lb_ao_upperright_widget)
        self.verticalLayout_7.setSpacing(0)
        self.verticalLayout_7.setObjectName(u"verticalLayout_7")
        self.verticalLayout_7.setContentsMargins(20, 11, -1, -1)
        self.account_pnl_label = QLabel(self.h_lb_ub_lb_ao_upperright_widget)
        self.account_pnl_label.setObjectName(u"account_pnl_label")
        self.account_pnl_label.setMinimumSize(QSize(0, 20))
        self.account_pnl_label.setMaximumSize(QSize(16777215, 20))
        self.account_pnl_label.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_7.addWidget(self.account_pnl_label)

        self.account_pnl_input_label = QLabel(self.h_lb_ub_lb_ao_upperright_widget)
        self.account_pnl_input_label.setObjectName(u"account_pnl_input_label")
        self.account_pnl_input_label.setMaximumSize(QSize(16777215, 40))
        font3 = QFont()
        font3.setPointSize(24)
        font3.setBold(True)
        self.account_pnl_input_label.setFont(font3)
        self.account_pnl_input_label.setStyleSheet(u"color: rgb(0, 172, 0);\n"
"")

        self.verticalLayout_7.addWidget(self.account_pnl_input_label)


        self.gridLayout.addWidget(self.h_lb_ub_lb_ao_upperright_widget, 0, 1, 1, 1)

        self.h_lb_ub_lb_ao_lowerleft_widget = QWidget(self.h_lb_ub_lb_accountoverview_widget)
        self.h_lb_ub_lb_ao_lowerleft_widget.setObjectName(u"h_lb_ub_lb_ao_lowerleft_widget")
        self.verticalLayout_6 = QVBoxLayout(self.h_lb_ub_lb_ao_lowerleft_widget)
        self.verticalLayout_6.setSpacing(0)
        self.verticalLayout_6.setObjectName(u"verticalLayout_6")
        self.available_balance_label = QLabel(self.h_lb_ub_lb_ao_lowerleft_widget)
        self.available_balance_label.setObjectName(u"available_balance_label")
        self.available_balance_label.setMinimumSize(QSize(0, 20))
        self.available_balance_label.setMaximumSize(QSize(16777215, 20))
        self.available_balance_label.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.available_balance_label.setIndent(10)

        self.verticalLayout_6.addWidget(self.available_balance_label)

        self.available_balance_input_label = QLabel(self.h_lb_ub_lb_ao_lowerleft_widget)
        self.available_balance_input_label.setObjectName(u"available_balance_input_label")
        self.available_balance_input_label.setMaximumSize(QSize(16777215, 40))
        font4 = QFont()
        font4.setPointSize(24)
        font4.setBold(True)
        font4.setItalic(False)
        self.available_balance_input_label.setFont(font4)
        self.available_balance_input_label.setIndent(10)

        self.verticalLayout_6.addWidget(self.available_balance_input_label)


        self.gridLayout.addWidget(self.h_lb_ub_lb_ao_lowerleft_widget, 1, 0, 1, 1)

        self.h_lb_ub_lb_ao_lowerright_widget = QWidget(self.h_lb_ub_lb_accountoverview_widget)
        self.h_lb_ub_lb_ao_lowerright_widget.setObjectName(u"h_lb_ub_lb_ao_lowerright_widget")
        self.verticalLayout_8 = QVBoxLayout(self.h_lb_ub_lb_ao_lowerright_widget)
        self.verticalLayout_8.setSpacing(0)
        self.verticalLayout_8.setObjectName(u"verticalLayout_8")
        self.verticalLayout_8.setContentsMargins(20, -1, -1, -1)
        self.unrealized_pnl_label = QLabel(self.h_lb_ub_lb_ao_lowerright_widget)
        self.unrealized_pnl_label.setObjectName(u"unrealized_pnl_label")
        self.unrealized_pnl_label.setMinimumSize(QSize(0, 20))
        self.unrealized_pnl_label.setMaximumSize(QSize(16777215, 20))
        self.unrealized_pnl_label.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_8.addWidget(self.unrealized_pnl_label)

        self.unrealized_pnl_input_label = QLabel(self.h_lb_ub_lb_ao_lowerright_widget)
        self.unrealized_pnl_input_label.setObjectName(u"unrealized_pnl_input_label")
        self.unrealized_pnl_input_label.setMaximumSize(QSize(16777215, 40))
        self.unrealized_pnl_input_label.setFont(font3)

        self.verticalLayout_8.addWidget(self.unrealized_pnl_input_label)


        self.gridLayout.addWidget(self.h_lb_ub_lb_ao_lowerright_widget, 1, 1, 1, 1)

        self.h_lb_ub_lb_ao_upperleft_widget = QWidget(self.h_lb_ub_lb_accountoverview_widget)
        self.h_lb_ub_lb_ao_upperleft_widget.setObjectName(u"h_lb_ub_lb_ao_upperleft_widget")
        self.verticalLayout_5 = QVBoxLayout(self.h_lb_ub_lb_ao_upperleft_widget)
        self.verticalLayout_5.setSpacing(0)
        self.verticalLayout_5.setObjectName(u"verticalLayout_5")
        self.total_balance_label = QLabel(self.h_lb_ub_lb_ao_upperleft_widget)
        self.total_balance_label.setObjectName(u"total_balance_label")
        self.total_balance_label.setMinimumSize(QSize(0, 20))
        self.total_balance_label.setMaximumSize(QSize(16777215, 20))
        self.total_balance_label.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.total_balance_label.setIndent(10)

        self.verticalLayout_5.addWidget(self.total_balance_label)

        self.total_balance_input_label = QLabel(self.h_lb_ub_lb_ao_upperleft_widget)
        self.total_balance_input_label.setObjectName(u"total_balance_input_label")
        sizePolicy4 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy4.setHorizontalStretch(0)
        sizePolicy4.setVerticalStretch(0)
        sizePolicy4.setHeightForWidth(self.total_balance_input_label.sizePolicy().hasHeightForWidth())
        self.total_balance_input_label.setSizePolicy(sizePolicy4)
        self.total_balance_input_label.setMaximumSize(QSize(16777215, 40))
        self.total_balance_input_label.setFont(font3)
        self.total_balance_input_label.setIndent(10)

        self.verticalLayout_5.addWidget(self.total_balance_input_label)


        self.gridLayout.addWidget(self.h_lb_ub_lb_ao_upperleft_widget, 0, 0, 1, 1)


        self.verticalLayout_3.addWidget(self.h_lb_ub_lb_accountoverview_widget)


        self.horizontalLayout_2.addWidget(self.h_lb_leftbase_widget)

        self.h_lb_rightbase_widget = QWidget(self.h_upperbase_widget)
        self.h_lb_rightbase_widget.setObjectName(u"h_lb_rightbase_widget")
        self.h_lb_rightbase_widget.setMaximumSize(QSize(16777215, 16777215))
        self.h_lb_rightbase_widget.setStyleSheet(u"background-color: rgb(38, 38, 38);")
        self.verticalLayout_10 = QVBoxLayout(self.h_lb_rightbase_widget)
        self.verticalLayout_10.setSpacing(0)
        self.verticalLayout_10.setObjectName(u"verticalLayout_10")
        self.verticalLayout_10.setContentsMargins(0, 0, 0, 11)
        self.h_strateres_widget = QWidget(self.h_lb_rightbase_widget)
        self.h_strateres_widget.setObjectName(u"h_strateres_widget")
        self.h_strateres_widget.setMinimumSize(QSize(0, 75))
        self.h_strateres_widget.setMaximumSize(QSize(16777215, 75))
        self.h_strateres_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.horizontalLayout_15 = QHBoxLayout(self.h_strateres_widget)
        self.horizontalLayout_15.setSpacing(0)
        self.horizontalLayout_15.setObjectName(u"horizontalLayout_15")
        self.horizontalLayout_15.setContentsMargins(0, 0, 20, 0)
        self.widget_4 = QWidget(self.h_strateres_widget)
        self.widget_4.setObjectName(u"widget_4")
        self.verticalLayout_26 = QVBoxLayout(self.widget_4)
        self.verticalLayout_26.setSpacing(0)
        self.verticalLayout_26.setObjectName(u"verticalLayout_26")
        self.verticalLayout_26.setContentsMargins(0, 11, 0, 11)
        self.strategies_label = QLabel(self.widget_4)
        self.strategies_label.setObjectName(u"strategies_label")
        self.strategies_label.setFont(font2)
        self.strategies_label.setIndent(20)

        self.verticalLayout_26.addWidget(self.strategies_label)

        self.manage_trading_strategies_label = QLabel(self.widget_4)
        self.manage_trading_strategies_label.setObjectName(u"manage_trading_strategies_label")
        self.manage_trading_strategies_label.setMinimumSize(QSize(0, 25))
        self.manage_trading_strategies_label.setMaximumSize(QSize(16777215, 25))
        self.manage_trading_strategies_label.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.manage_trading_strategies_label.setIndent(20)

        self.verticalLayout_26.addWidget(self.manage_trading_strategies_label)


        self.horizontalLayout_15.addWidget(self.widget_4)

        self.add_strategy_button = QPushButton(self.h_strateres_widget)
        self.add_strategy_button.setObjectName(u"add_strategy_button")
        self.add_strategy_button.setMinimumSize(QSize(50, 50))
        self.add_strategy_button.setMaximumSize(QSize(50, 50))
        icon7 = QIcon()
        icon7.addFile(u"../../resources/icons/plus.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.add_strategy_button.setIcon(icon7)
        self.add_strategy_button.setFlat(True)

        self.horizontalLayout_15.addWidget(self.add_strategy_button)


        self.verticalLayout_10.addWidget(self.h_strateres_widget)

        self.strategies_line = QFrame(self.h_lb_rightbase_widget)
        self.strategies_line.setObjectName(u"strategies_line")
        self.strategies_line.setStyleSheet(u"color: rgb(84, 84, 84);")
        self.strategies_line.setFrameShadow(QFrame.Shadow.Plain)
        self.strategies_line.setFrameShape(QFrame.Shape.HLine)

        self.verticalLayout_10.addWidget(self.strategies_line)

        self.strategies_scrollarea = QScrollArea(self.h_lb_rightbase_widget)
        self.strategies_scrollarea.setObjectName(u"strategies_scrollarea")
        sizePolicy5 = QSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        sizePolicy5.setHorizontalStretch(0)
        sizePolicy5.setVerticalStretch(0)
        sizePolicy5.setHeightForWidth(self.strategies_scrollarea.sizePolicy().hasHeightForWidth())
        self.strategies_scrollarea.setSizePolicy(sizePolicy5)
        self.strategies_scrollarea.setFrameShape(QFrame.Shape.NoFrame)
        self.strategies_scrollarea.setFrameShadow(QFrame.Shadow.Plain)
        self.strategies_scrollarea.setWidgetResizable(True)
        self.strategies_scrollarea.setAlignment(Qt.AlignmentFlag.AlignHCenter|Qt.AlignmentFlag.AlignTop)
        self.h_strategiesarea_widget = QWidget()
        self.h_strategiesarea_widget.setObjectName(u"h_strategiesarea_widget")
        self.h_strategiesarea_widget.setGeometry(QRect(0, 0, 593, 461))
        sizePolicy5.setHeightForWidth(self.h_strategiesarea_widget.sizePolicy().hasHeightForWidth())
        self.h_strategiesarea_widget.setSizePolicy(sizePolicy5)
        self.verticalLayout_32 = QVBoxLayout(self.h_strategiesarea_widget)
        self.verticalLayout_32.setSpacing(5)
        self.verticalLayout_32.setObjectName(u"verticalLayout_32")
        self.verticalLayout_32.setContentsMargins(5, 5, 5, 5)
        self.strategies_holder_widget = QWidget(self.h_strategiesarea_widget)
        self.strategies_holder_widget.setObjectName(u"strategies_holder_widget")
        self.strategies_holder_widget.setMinimumSize(QSize(0, 0))
        self.verticalLayout_12 = QVBoxLayout(self.strategies_holder_widget)
        self.verticalLayout_12.setSpacing(5)
        self.verticalLayout_12.setObjectName(u"verticalLayout_12")
        self.verticalLayout_12.setContentsMargins(0, 0, 0, 0)

        self.verticalLayout_32.addWidget(self.strategies_holder_widget, 0, Qt.AlignTop)

        self.strategies_scrollarea.setWidget(self.h_strategiesarea_widget)

        self.verticalLayout_10.addWidget(self.strategies_scrollarea)


        self.horizontalLayout_2.addWidget(self.h_lb_rightbase_widget)


        self.verticalLayout_2.addWidget(self.h_upperbase_widget)

        self.h_lowerbase_widget = QWidget(self.h_leftbase_widget)
        self.h_lowerbase_widget.setObjectName(u"h_lowerbase_widget")
        sizePolicy6 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy6.setHorizontalStretch(0)
        sizePolicy6.setVerticalStretch(4)
        sizePolicy6.setHeightForWidth(self.h_lowerbase_widget.sizePolicy().hasHeightForWidth())
        self.h_lowerbase_widget.setSizePolicy(sizePolicy6)
        self.h_lowerbase_widget.setStyleSheet(u"background-color: rgb(38, 38, 38);")
        self.verticalLayout_9 = QVBoxLayout(self.h_lowerbase_widget)
        self.verticalLayout_9.setSpacing(0)
        self.verticalLayout_9.setObjectName(u"verticalLayout_9")
        self.verticalLayout_9.setContentsMargins(0, 0, 0, 0)
        self.operations_tabwidget = QTabWidget(self.h_lowerbase_widget)
        self.operations_tabwidget.setObjectName(u"operations_tabwidget")
        self.operations_tabwidget.setTabShape(QTabWidget.TabShape.Rounded)
        self.operations_tabwidget.setDocumentMode(False)
        self.h_positionsarea_widget = QWidget()
        self.h_positionsarea_widget.setObjectName(u"h_positionsarea_widget")
        self.verticalLayout_13 = QVBoxLayout(self.h_positionsarea_widget)
        self.verticalLayout_13.setSpacing(5)
        self.verticalLayout_13.setObjectName(u"verticalLayout_13")
        self.verticalLayout_13.setContentsMargins(5, 5, 5, 5)
        self.h_positionbase_widget = QWidget(self.h_positionsarea_widget)
        self.h_positionbase_widget.setObjectName(u"h_positionbase_widget")
        self.h_positionbase_widget.setMinimumSize(QSize(0, 75))
        self.h_positionbase_widget.setMaximumSize(QSize(16777215, 75))
        self.h_positionbase_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.horizontalLayout_4 = QHBoxLayout(self.h_positionbase_widget)
        self.horizontalLayout_4.setSpacing(50)
        self.horizontalLayout_4.setObjectName(u"horizontalLayout_4")
        self.horizontalLayout_4.setContentsMargins(20, -1, 20, -1)
        self.radioButton = QRadioButton(self.h_positionbase_widget)
        self.radioButton.setObjectName(u"radioButton")
        sizePolicy7 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        sizePolicy7.setHorizontalStretch(0)
        sizePolicy7.setVerticalStretch(0)
        sizePolicy7.setHeightForWidth(self.radioButton.sizePolicy().hasHeightForWidth())
        self.radioButton.setSizePolicy(sizePolicy7)

        self.horizontalLayout_4.addWidget(self.radioButton)

        self.label_18 = QLabel(self.h_positionbase_widget)
        self.label_18.setObjectName(u"label_18")
        sizePolicy4.setHeightForWidth(self.label_18.sizePolicy().hasHeightForWidth())
        self.label_18.setSizePolicy(sizePolicy4)
        self.label_18.setMaximumSize(QSize(16777215, 16777215))
        font5 = QFont()
        font5.setPointSize(16)
        font5.setBold(True)
        self.label_18.setFont(font5)
        self.label_18.setIndent(0)

        self.horizontalLayout_4.addWidget(self.label_18)

        self.widget_26 = QWidget(self.h_positionbase_widget)
        self.widget_26.setObjectName(u"widget_26")
        sizePolicy4.setHeightForWidth(self.widget_26.sizePolicy().hasHeightForWidth())
        self.widget_26.setSizePolicy(sizePolicy4)
        self.verticalLayout_21 = QVBoxLayout(self.widget_26)
        self.verticalLayout_21.setSpacing(0)
        self.verticalLayout_21.setObjectName(u"verticalLayout_21")
        self.verticalLayout_21.setContentsMargins(0, 7, 0, 5)
        self.label_26 = QLabel(self.widget_26)
        self.label_26.setObjectName(u"label_26")
        font6 = QFont()
        font6.setBold(True)
        self.label_26.setFont(font6)

        self.verticalLayout_21.addWidget(self.label_26)

        self.label_19 = QLabel(self.widget_26)
        self.label_19.setObjectName(u"label_19")
        sizePolicy.setHeightForWidth(self.label_19.sizePolicy().hasHeightForWidth())
        self.label_19.setSizePolicy(sizePolicy)
        font7 = QFont()
        font7.setPointSize(9)
        font7.setBold(True)
        self.label_19.setFont(font7)
        self.label_19.setStyleSheet(u"color: rgb(0, 172, 0);\n"
"")

        self.verticalLayout_21.addWidget(self.label_19)


        self.horizontalLayout_4.addWidget(self.widget_26)

        self.widget_25 = QWidget(self.h_positionbase_widget)
        self.widget_25.setObjectName(u"widget_25")
        sizePolicy4.setHeightForWidth(self.widget_25.sizePolicy().hasHeightForWidth())
        self.widget_25.setSizePolicy(sizePolicy4)
        self.verticalLayout_20 = QVBoxLayout(self.widget_25)
        self.verticalLayout_20.setObjectName(u"verticalLayout_20")
        self.verticalLayout_20.setContentsMargins(0, 7, 0, 7)
        self.label_24 = QLabel(self.widget_25)
        self.label_24.setObjectName(u"label_24")
        self.label_24.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_20.addWidget(self.label_24)

        self.label_25 = QLabel(self.widget_25)
        self.label_25.setObjectName(u"label_25")
        font8 = QFont()
        font8.setPointSize(10)
        self.label_25.setFont(font8)

        self.verticalLayout_20.addWidget(self.label_25)


        self.horizontalLayout_4.addWidget(self.widget_25)

        self.widget_23 = QWidget(self.h_positionbase_widget)
        self.widget_23.setObjectName(u"widget_23")
        sizePolicy4.setHeightForWidth(self.widget_23.sizePolicy().hasHeightForWidth())
        self.widget_23.setSizePolicy(sizePolicy4)
        self.verticalLayout_18 = QVBoxLayout(self.widget_23)
        self.verticalLayout_18.setObjectName(u"verticalLayout_18")
        self.verticalLayout_18.setContentsMargins(0, 7, 0, 7)
        self.label_20 = QLabel(self.widget_23)
        self.label_20.setObjectName(u"label_20")
        self.label_20.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_18.addWidget(self.label_20)

        self.label_21 = QLabel(self.widget_23)
        self.label_21.setObjectName(u"label_21")
        self.label_21.setFont(font8)

        self.verticalLayout_18.addWidget(self.label_21)


        self.horizontalLayout_4.addWidget(self.widget_23)

        self.widget_24 = QWidget(self.h_positionbase_widget)
        self.widget_24.setObjectName(u"widget_24")
        sizePolicy4.setHeightForWidth(self.widget_24.sizePolicy().hasHeightForWidth())
        self.widget_24.setSizePolicy(sizePolicy4)
        self.verticalLayout_19 = QVBoxLayout(self.widget_24)
        self.verticalLayout_19.setObjectName(u"verticalLayout_19")
        self.verticalLayout_19.setContentsMargins(0, 7, 0, 7)
        self.label_22 = QLabel(self.widget_24)
        self.label_22.setObjectName(u"label_22")
        self.label_22.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_19.addWidget(self.label_22)

        self.label_23 = QLabel(self.widget_24)
        self.label_23.setObjectName(u"label_23")
        self.label_23.setFont(font8)

        self.verticalLayout_19.addWidget(self.label_23)


        self.horizontalLayout_4.addWidget(self.widget_24)

        self.widget_27 = QWidget(self.h_positionbase_widget)
        self.widget_27.setObjectName(u"widget_27")
        sizePolicy4.setHeightForWidth(self.widget_27.sizePolicy().hasHeightForWidth())
        self.widget_27.setSizePolicy(sizePolicy4)
        self.verticalLayout_22 = QVBoxLayout(self.widget_27)
        self.verticalLayout_22.setSpacing(7)
        self.verticalLayout_22.setObjectName(u"verticalLayout_22")
        self.verticalLayout_22.setContentsMargins(0, 7, 0, 7)
        self.label_27 = QLabel(self.widget_27)
        self.label_27.setObjectName(u"label_27")
        self.label_27.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_22.addWidget(self.label_27)

        self.label_28 = QLabel(self.widget_27)
        self.label_28.setObjectName(u"label_28")
        self.label_28.setFont(font8)

        self.verticalLayout_22.addWidget(self.label_28)


        self.horizontalLayout_4.addWidget(self.widget_27)

        self.widget_30 = QWidget(self.h_positionbase_widget)
        self.widget_30.setObjectName(u"widget_30")
        sizePolicy4.setHeightForWidth(self.widget_30.sizePolicy().hasHeightForWidth())
        self.widget_30.setSizePolicy(sizePolicy4)
        self.verticalLayout_25 = QVBoxLayout(self.widget_30)
        self.verticalLayout_25.setObjectName(u"verticalLayout_25")
        self.verticalLayout_25.setContentsMargins(0, 7, 0, 7)
        self.label_33 = QLabel(self.widget_30)
        self.label_33.setObjectName(u"label_33")
        self.label_33.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_25.addWidget(self.label_33)

        self.label_34 = QLabel(self.widget_30)
        self.label_34.setObjectName(u"label_34")
        self.label_34.setFont(font8)

        self.verticalLayout_25.addWidget(self.label_34)


        self.horizontalLayout_4.addWidget(self.widget_30)

        self.widget_28 = QWidget(self.h_positionbase_widget)
        self.widget_28.setObjectName(u"widget_28")
        sizePolicy4.setHeightForWidth(self.widget_28.sizePolicy().hasHeightForWidth())
        self.widget_28.setSizePolicy(sizePolicy4)
        self.verticalLayout_23 = QVBoxLayout(self.widget_28)
        self.verticalLayout_23.setObjectName(u"verticalLayout_23")
        self.verticalLayout_23.setContentsMargins(0, 7, 0, 7)
        self.label_29 = QLabel(self.widget_28)
        self.label_29.setObjectName(u"label_29")
        self.label_29.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_23.addWidget(self.label_29)

        self.label_30 = QLabel(self.widget_28)
        self.label_30.setObjectName(u"label_30")
        self.label_30.setFont(font8)

        self.verticalLayout_23.addWidget(self.label_30)


        self.horizontalLayout_4.addWidget(self.widget_28)

        self.widget_29 = QWidget(self.h_positionbase_widget)
        self.widget_29.setObjectName(u"widget_29")
        sizePolicy4.setHeightForWidth(self.widget_29.sizePolicy().hasHeightForWidth())
        self.widget_29.setSizePolicy(sizePolicy4)
        self.verticalLayout_24 = QVBoxLayout(self.widget_29)
        self.verticalLayout_24.setObjectName(u"verticalLayout_24")
        self.verticalLayout_24.setContentsMargins(0, 7, 0, 7)
        self.label_31 = QLabel(self.widget_29)
        self.label_31.setObjectName(u"label_31")
        self.label_31.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.label_31.setIndent(5)

        self.verticalLayout_24.addWidget(self.label_31)

        self.label_32 = QLabel(self.widget_29)
        self.label_32.setObjectName(u"label_32")
        font9 = QFont()
        font9.setPointSize(10)
        font9.setBold(True)
        self.label_32.setFont(font9)
        self.label_32.setStyleSheet(u"color: rgb(0, 172, 0);\n"
"")

        self.verticalLayout_24.addWidget(self.label_32)


        self.horizontalLayout_4.addWidget(self.widget_29)


        self.verticalLayout_13.addWidget(self.h_positionbase_widget)

        self.positions_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_13.addItem(self.positions_spacer)

        self.operations_tabwidget.addTab(self.h_positionsarea_widget, "")
        self.h_ordersarea_widget = QWidget()
        self.h_ordersarea_widget.setObjectName(u"h_ordersarea_widget")
        self.verticalLayout_17 = QVBoxLayout(self.h_ordersarea_widget)
        self.verticalLayout_17.setSpacing(5)
        self.verticalLayout_17.setObjectName(u"verticalLayout_17")
        self.verticalLayout_17.setContentsMargins(5, 5, 5, 5)
        self.h_orderbase_widget = QWidget(self.h_ordersarea_widget)
        self.h_orderbase_widget.setObjectName(u"h_orderbase_widget")
        self.h_orderbase_widget.setMinimumSize(QSize(0, 75))
        self.h_orderbase_widget.setMaximumSize(QSize(16777215, 75))
        self.h_orderbase_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.horizontalLayout_7 = QHBoxLayout(self.h_orderbase_widget)
        self.horizontalLayout_7.setSpacing(50)
        self.horizontalLayout_7.setObjectName(u"horizontalLayout_7")
        self.horizontalLayout_7.setContentsMargins(20, -1, 20, -1)
        self.radioButton_2 = QRadioButton(self.h_orderbase_widget)
        self.radioButton_2.setObjectName(u"radioButton_2")
        sizePolicy7.setHeightForWidth(self.radioButton_2.sizePolicy().hasHeightForWidth())
        self.radioButton_2.setSizePolicy(sizePolicy7)

        self.horizontalLayout_7.addWidget(self.radioButton_2)

        self.label_36 = QLabel(self.h_orderbase_widget)
        self.label_36.setObjectName(u"label_36")
        sizePolicy4.setHeightForWidth(self.label_36.sizePolicy().hasHeightForWidth())
        self.label_36.setSizePolicy(sizePolicy4)
        self.label_36.setMaximumSize(QSize(16777215, 16777215))
        self.label_36.setFont(font5)
        self.label_36.setIndent(0)

        self.horizontalLayout_7.addWidget(self.label_36)

        self.label_37 = QLabel(self.h_orderbase_widget)
        self.label_37.setObjectName(u"label_37")
        sizePolicy4.setHeightForWidth(self.label_37.sizePolicy().hasHeightForWidth())
        self.label_37.setSizePolicy(sizePolicy4)
        self.label_37.setMaximumSize(QSize(125, 16777215))
        font10 = QFont()
        font10.setBold(False)
        self.label_37.setFont(font10)
        self.label_37.setIndent(0)

        self.horizontalLayout_7.addWidget(self.label_37)

        self.label_38 = QLabel(self.h_orderbase_widget)
        self.label_38.setObjectName(u"label_38")
        sizePolicy4.setHeightForWidth(self.label_38.sizePolicy().hasHeightForWidth())
        self.label_38.setSizePolicy(sizePolicy4)
        self.label_38.setMaximumSize(QSize(125, 16777215))
        self.label_38.setFont(font7)
        self.label_38.setStyleSheet(u"color: rgb(0, 172, 0);\n"
"")
        self.label_38.setIndent(0)

        self.horizontalLayout_7.addWidget(self.label_38)

        self.widget_35 = QWidget(self.h_orderbase_widget)
        self.widget_35.setObjectName(u"widget_35")
        sizePolicy4.setHeightForWidth(self.widget_35.sizePolicy().hasHeightForWidth())
        self.widget_35.setSizePolicy(sizePolicy4)
        self.verticalLayout_27 = QVBoxLayout(self.widget_35)
        self.verticalLayout_27.setObjectName(u"verticalLayout_27")
        self.verticalLayout_27.setContentsMargins(0, 7, 0, 7)
        self.label_39 = QLabel(self.widget_35)
        self.label_39.setObjectName(u"label_39")
        self.label_39.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_27.addWidget(self.label_39)

        self.label_40 = QLabel(self.widget_35)
        self.label_40.setObjectName(u"label_40")
        self.label_40.setFont(font8)

        self.verticalLayout_27.addWidget(self.label_40)


        self.horizontalLayout_7.addWidget(self.widget_35)

        self.widget_36 = QWidget(self.h_orderbase_widget)
        self.widget_36.setObjectName(u"widget_36")
        sizePolicy4.setHeightForWidth(self.widget_36.sizePolicy().hasHeightForWidth())
        self.widget_36.setSizePolicy(sizePolicy4)
        self.verticalLayout_28 = QVBoxLayout(self.widget_36)
        self.verticalLayout_28.setObjectName(u"verticalLayout_28")
        self.verticalLayout_28.setContentsMargins(0, 7, 0, 7)
        self.label_41 = QLabel(self.widget_36)
        self.label_41.setObjectName(u"label_41")
        self.label_41.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_28.addWidget(self.label_41)

        self.label_42 = QLabel(self.widget_36)
        self.label_42.setObjectName(u"label_42")
        self.label_42.setFont(font8)

        self.verticalLayout_28.addWidget(self.label_42)


        self.horizontalLayout_7.addWidget(self.widget_36)

        self.widget_37 = QWidget(self.h_orderbase_widget)
        self.widget_37.setObjectName(u"widget_37")
        sizePolicy4.setHeightForWidth(self.widget_37.sizePolicy().hasHeightForWidth())
        self.widget_37.setSizePolicy(sizePolicy4)
        self.verticalLayout_29 = QVBoxLayout(self.widget_37)
        self.verticalLayout_29.setObjectName(u"verticalLayout_29")
        self.verticalLayout_29.setContentsMargins(0, 7, 0, 7)
        self.label_43 = QLabel(self.widget_37)
        self.label_43.setObjectName(u"label_43")
        self.label_43.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_29.addWidget(self.label_43)

        self.label_44 = QLabel(self.widget_37)
        self.label_44.setObjectName(u"label_44")
        self.label_44.setFont(font8)

        self.verticalLayout_29.addWidget(self.label_44)


        self.horizontalLayout_7.addWidget(self.widget_37)

        self.widget_38 = QWidget(self.h_orderbase_widget)
        self.widget_38.setObjectName(u"widget_38")
        sizePolicy4.setHeightForWidth(self.widget_38.sizePolicy().hasHeightForWidth())
        self.widget_38.setSizePolicy(sizePolicy4)
        self.verticalLayout_30 = QVBoxLayout(self.widget_38)
        self.verticalLayout_30.setSpacing(7)
        self.verticalLayout_30.setObjectName(u"verticalLayout_30")
        self.verticalLayout_30.setContentsMargins(0, 7, 0, 7)
        self.label_45 = QLabel(self.widget_38)
        self.label_45.setObjectName(u"label_45")
        self.label_45.setStyleSheet(u"color: rgb(125, 125, 125);")

        self.verticalLayout_30.addWidget(self.label_45)

        self.label_46 = QLabel(self.widget_38)
        self.label_46.setObjectName(u"label_46")
        self.label_46.setFont(font8)
        self.label_46.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.verticalLayout_30.addWidget(self.label_46)


        self.horizontalLayout_7.addWidget(self.widget_38)

        self.widget_41 = QWidget(self.h_orderbase_widget)
        self.widget_41.setObjectName(u"widget_41")
        self.verticalLayout_33 = QVBoxLayout(self.widget_41)
        self.verticalLayout_33.setObjectName(u"verticalLayout_33")
        self.verticalLayout_33.setContentsMargins(0, 7, 0, 7)
        self.label_51 = QLabel(self.widget_41)
        self.label_51.setObjectName(u"label_51")
        self.label_51.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.label_51.setIndent(0)

        self.verticalLayout_33.addWidget(self.label_51)

        self.label_52 = QLabel(self.widget_41)
        self.label_52.setObjectName(u"label_52")
        self.label_52.setFont(font9)
        self.label_52.setStyleSheet(u"color: rgb(0, 172, 0);\n"
"")

        self.verticalLayout_33.addWidget(self.label_52)


        self.horizontalLayout_7.addWidget(self.widget_41)

        self.delete_order_button = QPushButton(self.h_orderbase_widget)
        self.delete_order_button.setObjectName(u"delete_order_button")
        self.delete_order_button.setMinimumSize(QSize(20, 20))
        self.delete_order_button.setMaximumSize(QSize(20, 16777215))
        icon8 = QIcon()
        icon8.addFile(u"../../resources/icons/bin.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.delete_order_button.setIcon(icon8)
        self.delete_order_button.setIconSize(QSize(17, 17))
        self.delete_order_button.setFlat(True)

        self.horizontalLayout_7.addWidget(self.delete_order_button)


        self.verticalLayout_17.addWidget(self.h_orderbase_widget)

        self.orders_spacer = QSpacerItem(20, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

        self.verticalLayout_17.addItem(self.orders_spacer)

        self.operations_tabwidget.addTab(self.h_ordersarea_widget, "")

        self.verticalLayout_9.addWidget(self.operations_tabwidget)


        self.verticalLayout_2.addWidget(self.h_lowerbase_widget)


        self.horizontalLayout.addWidget(self.h_leftbase_widget)

        self.h_rightbase_widget = QWidget(self.home_widget)
        self.h_rightbase_widget.setObjectName(u"h_rightbase_widget")
        sizePolicy8 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy8.setHorizontalStretch(3)
        sizePolicy8.setVerticalStretch(0)
        sizePolicy8.setHeightForWidth(self.h_rightbase_widget.sizePolicy().hasHeightForWidth())
        self.h_rightbase_widget.setSizePolicy(sizePolicy8)
        self.h_rightbase_widget.setStyleSheet(u"background-color: rgb(38, 38, 38);")
        self.verticalLayout_11 = QVBoxLayout(self.h_rightbase_widget)
        self.verticalLayout_11.setSpacing(0)
        self.verticalLayout_11.setObjectName(u"verticalLayout_11")
        self.verticalLayout_11.setContentsMargins(0, 0, 0, 0)
        self.h_activitylog_widget = QWidget(self.h_rightbase_widget)
        self.h_activitylog_widget.setObjectName(u"h_activitylog_widget")
        self.h_activitylog_widget.setMinimumSize(QSize(0, 75))
        self.h_activitylog_widget.setMaximumSize(QSize(16777215, 75))
        self.h_activitylog_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.horizontalLayout_10 = QHBoxLayout(self.h_activitylog_widget)
        self.horizontalLayout_10.setSpacing(0)
        self.horizontalLayout_10.setObjectName(u"horizontalLayout_10")
        self.horizontalLayout_10.setContentsMargins(0, 0, 0, 0)
        self.activitylong_holder_widget = QWidget(self.h_activitylog_widget)
        self.activitylong_holder_widget.setObjectName(u"activitylong_holder_widget")
        self.verticalLayout_36 = QVBoxLayout(self.activitylong_holder_widget)
        self.verticalLayout_36.setSpacing(0)
        self.verticalLayout_36.setObjectName(u"verticalLayout_36")
        self.verticalLayout_36.setContentsMargins(0, 11, 0, 11)
        self.activitylog_label = QLabel(self.activitylong_holder_widget)
        self.activitylog_label.setObjectName(u"activitylog_label")
        self.activitylog_label.setFont(font2)
        self.activitylog_label.setIndent(20)

        self.verticalLayout_36.addWidget(self.activitylog_label)

        self.recent_system_activity_and_events_label = QLabel(self.activitylong_holder_widget)
        self.recent_system_activity_and_events_label.setObjectName(u"recent_system_activity_and_events_label")
        self.recent_system_activity_and_events_label.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.recent_system_activity_and_events_label.setIndent(20)

        self.verticalLayout_36.addWidget(self.recent_system_activity_and_events_label)


        self.horizontalLayout_10.addWidget(self.activitylong_holder_widget)

        self.savelog_button = QPushButton(self.h_activitylog_widget)
        self.savelog_button.setObjectName(u"savelog_button")
        self.savelog_button.setMinimumSize(QSize(75, 75))
        self.savelog_button.setMaximumSize(QSize(75, 75))
        icon9 = QIcon()
        icon9.addFile(u"../../resources/icons/download.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.savelog_button.setIcon(icon9)
        self.savelog_button.setIconSize(QSize(30, 30))
        self.savelog_button.setFlat(True)

        self.horizontalLayout_10.addWidget(self.savelog_button)


        self.verticalLayout_11.addWidget(self.h_activitylog_widget)

        self.activitylog_line = QFrame(self.h_rightbase_widget)
        self.activitylog_line.setObjectName(u"activitylog_line")
        self.activitylog_line.setStyleSheet(u"color: rgb(84, 84, 84);")
        self.activitylog_line.setFrameShadow(QFrame.Shadow.Plain)
        self.activitylog_line.setFrameShape(QFrame.Shape.HLine)

        self.verticalLayout_11.addWidget(self.activitylog_line)

        self.activitylog_scrollarea = QScrollArea(self.h_rightbase_widget)
        self.activitylog_scrollarea.setObjectName(u"activitylog_scrollarea")
        self.activitylog_scrollarea.setFrameShape(QFrame.Shape.NoFrame)
        self.activitylog_scrollarea.setFrameShadow(QFrame.Shadow.Plain)
        self.activitylog_scrollarea.setWidgetResizable(True)
        self.h_logarea_widget = QWidget()
        self.h_logarea_widget.setObjectName(u"h_logarea_widget")
        self.h_logarea_widget.setGeometry(QRect(0, 0, 553, 130))
        self.verticalLayout_35 = QVBoxLayout(self.h_logarea_widget)
        self.verticalLayout_35.setSpacing(5)
        self.verticalLayout_35.setObjectName(u"verticalLayout_35")
        self.verticalLayout_35.setContentsMargins(5, 5, 5, 5)
        self.logbase_widget = QWidget(self.h_logarea_widget)
        self.logbase_widget.setObjectName(u"logbase_widget")
        self.logbase_widget.setMinimumSize(QSize(0, 75))
        self.logbase_widget.setMaximumSize(QSize(16777215, 75))
        self.logbase_widget.setStyleSheet(u"background-color: rgb(47, 47, 47);")
        self.verticalLayout_16 = QVBoxLayout(self.logbase_widget)
        self.verticalLayout_16.setSpacing(0)
        self.verticalLayout_16.setObjectName(u"verticalLayout_16")
        self.verticalLayout_16.setContentsMargins(0, 0, 0, 0)
        self.widget_43 = QWidget(self.logbase_widget)
        self.widget_43.setObjectName(u"widget_43")
        self.horizontalLayout_12 = QHBoxLayout(self.widget_43)
        self.horizontalLayout_12.setObjectName(u"horizontalLayout_12")
        self.horizontalLayout_12.setContentsMargins(-1, -1, -1, 5)
        self.info_icon_button = QPushButton(self.widget_43)
        self.info_icon_button.setObjectName(u"info_icon_button")
        self.info_icon_button.setMinimumSize(QSize(20, 20))
        self.info_icon_button.setMaximumSize(QSize(20, 20))
        icon10 = QIcon()
        icon10.addFile(u"../../resources/icons/info_yellow.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.info_icon_button.setIcon(icon10)
        self.info_icon_button.setFlat(True)

        self.horizontalLayout_12.addWidget(self.info_icon_button)

        self.label_53 = QLabel(self.widget_43)
        self.label_53.setObjectName(u"label_53")
        font11 = QFont()
        font11.setPointSize(9)
        font11.setBold(True)
        font11.setItalic(False)
        self.label_53.setFont(font11)

        self.horizontalLayout_12.addWidget(self.label_53)


        self.verticalLayout_16.addWidget(self.widget_43)

        self.widget_44 = QWidget(self.logbase_widget)
        self.widget_44.setObjectName(u"widget_44")
        self.widget_44.setMaximumSize(QSize(16777215, 16777215))
        self.horizontalLayout_11 = QHBoxLayout(self.widget_44)
        self.horizontalLayout_11.setObjectName(u"horizontalLayout_11")
        self.horizontalLayout_11.setContentsMargins(-1, 0, -1, 11)
        self.time_icon_button = QPushButton(self.widget_44)
        self.time_icon_button.setObjectName(u"time_icon_button")
        self.time_icon_button.setMinimumSize(QSize(15, 15))
        self.time_icon_button.setMaximumSize(QSize(15, 15))
        icon11 = QIcon()
        icon11.addFile(u"../../resources/icons/clock_gray.png", QSize(), QIcon.Mode.Normal, QIcon.State.Off)
        self.time_icon_button.setIcon(icon11)
        self.time_icon_button.setIconSize(QSize(15, 15))
        self.time_icon_button.setFlat(True)

        self.horizontalLayout_11.addWidget(self.time_icon_button)

        self.label_50 = QLabel(self.widget_44)
        self.label_50.setObjectName(u"label_50")
        self.label_50.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.label_50.setAlignment(Qt.AlignmentFlag.AlignLeading|Qt.AlignmentFlag.AlignLeft|Qt.AlignmentFlag.AlignVCenter)
        self.label_50.setIndent(5)

        self.horizontalLayout_11.addWidget(self.label_50)

        self.label_54 = QLabel(self.widget_44)
        self.label_54.setObjectName(u"label_54")
        self.label_54.setFont(font6)
        self.label_54.setStyleSheet(u"color: rgb(0, 111, 255);")
        self.label_54.setAlignment(Qt.AlignmentFlag.AlignRight|Qt.AlignmentFlag.AlignTrailing|Qt.AlignmentFlag.AlignVCenter)
        self.label_54.setIndent(10)

        self.horizontalLayout_11.addWidget(self.label_54)


        self.verticalLayout_16.addWidget(self.widget_44)


        self.verticalLayout_35.addWidget(self.logbase_widget)

        self.activitylog_scrollarea.setWidget(self.h_logarea_widget)

        self.verticalLayout_11.addWidget(self.activitylog_scrollarea, 0, Qt.AlignTop)


        self.horizontalLayout.addWidget(self.h_rightbase_widget)


        self.verticalLayout.addWidget(self.home_widget)

        self.line_2 = QFrame(self.central_widget)
        self.line_2.setObjectName(u"line_2")
        self.line_2.setStyleSheet(u"color: rgb(84, 84, 84);")
        self.line_2.setFrameShadow(QFrame.Shadow.Plain)
        self.line_2.setFrameShape(QFrame.Shape.HLine)

        self.verticalLayout.addWidget(self.line_2)

        self.status_widget = QWidget(self.central_widget)
        self.status_widget.setObjectName(u"status_widget")
        self.status_widget.setMinimumSize(QSize(0, 20))
        self.status_widget.setMaximumSize(QSize(16777215, 20))
        self.horizontalLayout_6 = QHBoxLayout(self.status_widget)
        self.horizontalLayout_6.setObjectName(u"horizontalLayout_6")
        self.horizontalLayout_6.setContentsMargins(0, 0, 0, 0)
        self.widget_2 = QWidget(self.status_widget)
        self.widget_2.setObjectName(u"widget_2")
        sizePolicy9 = QSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
        sizePolicy9.setHorizontalStretch(5)
        sizePolicy9.setVerticalStretch(0)
        sizePolicy9.setHeightForWidth(self.widget_2.sizePolicy().hasHeightForWidth())
        self.widget_2.setSizePolicy(sizePolicy9)
        self.horizontalLayout_13 = QHBoxLayout(self.widget_2)
        self.horizontalLayout_13.setSpacing(0)
        self.horizontalLayout_13.setObjectName(u"horizontalLayout_13")
        self.horizontalLayout_13.setContentsMargins(0, 0, 0, 0)
        self.status_label = QLabel(self.widget_2)
        self.status_label.setObjectName(u"status_label")
        self.status_label.setMinimumSize(QSize(0, 0))
        self.status_label.setMaximumSize(QSize(16777215, 16777215))
        self.status_label.setIndent(5)

        self.horizontalLayout_13.addWidget(self.status_label)


        self.horizontalLayout_6.addWidget(self.widget_2)

        self.widget_3 = QWidget(self.status_widget)
        self.widget_3.setObjectName(u"widget_3")
        sizePolicy10 = QSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Preferred)
        sizePolicy10.setHorizontalStretch(5)
        sizePolicy10.setVerticalStretch(0)
        sizePolicy10.setHeightForWidth(self.widget_3.sizePolicy().hasHeightForWidth())
        self.widget_3.setSizePolicy(sizePolicy10)
        self.widget_3.setMinimumSize(QSize(300, 0))
        self.widget_3.setMaximumSize(QSize(16777215, 16777215))
        self.horizontalLayout_14 = QHBoxLayout(self.widget_3)
        self.horizontalLayout_14.setSpacing(0)
        self.horizontalLayout_14.setObjectName(u"horizontalLayout_14")
        self.horizontalLayout_14.setContentsMargins(0, 0, 10, 0)
        self.label_3 = QLabel(self.widget_3)
        self.label_3.setObjectName(u"label_3")
        sizePolicy.setHeightForWidth(self.label_3.sizePolicy().hasHeightForWidth())
        self.label_3.setSizePolicy(sizePolicy)
        self.label_3.setMinimumSize(QSize(105, 0))
        self.label_3.setMaximumSize(QSize(105, 16777215))
        self.label_3.setStyleSheet(u"color: rgb(125, 125, 125);")
        self.label_3.setIndent(0)

        self.horizontalLayout_14.addWidget(self.label_3)

        self.open_positions_input_label = QLabel(self.widget_3)
        self.open_positions_input_label.setObjectName(u"open_positions_input_label")
        sizePolicy.setHeightForWidth(self.open_positions_input_label.sizePolicy().hasHeightForWidth())
        self.open_positions_input_label.setSizePolicy(sizePolicy)
        self.open_positions_input_label.setMinimumSize(QSize(25, 0))
        self.open_positions_input_label.setMaximumSize(QSize(25, 1000))
        self.open_positions_input_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.open_positions_input_label.setIndent(0)

        self.horizontalLayout_14.addWidget(self.open_positions_input_label)

        self.horizontalSpacer_6 = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)

        self.horizontalLayout_14.addItem(self.horizontalSpacer_6)

        self.time_label = QLabel(self.widget_3)
        self.time_label.setObjectName(u"time_label")
        self.time_label.setMinimumSize(QSize(130, 0))
        self.time_label.setMaximumSize(QSize(800, 16777215))
        font12 = QFont()
        font12.setPointSize(8)
        self.time_label.setFont(font12)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setWordWrap(False)
        self.time_label.setIndent(10)
        self.time_label.setOpenExternalLinks(False)

        self.horizontalLayout_14.addWidget(self.time_label)


        self.horizontalLayout_6.addWidget(self.widget_3)


        self.verticalLayout.addWidget(self.status_widget)

        dreammachine.setCentralWidget(self.central_widget)

        self.retranslateUi(dreammachine)

        self.operations_tabwidget.setCurrentIndex(1)


        QMetaObject.connectSlotsByName(dreammachine)
    # setupUi

    def retranslateUi(self, dreammachine):
        dreammachine.setWindowTitle(QCoreApplication.translate("dreammachine", u"dreammachine", None))
        self.app_icon_button.setText("")
        self.label.setText(QCoreApplication.translate("dreammachine", u"DREAMMACHINE", None))
#if QT_CONFIG(statustip)
        self.label_2.setStatusTip("")
#endif // QT_CONFIG(statustip)
        self.label_2.setText(QCoreApplication.translate("dreammachine", u"ONLINE", None))
        self.run_button.setText("")
        self.settings_button.setText("")
        self.minimize_button.setText("")
        self.maximize_button.setText("")
        self.close_button.setText("")
        self.dashboard_label.setText(QCoreApplication.translate("dreammachine", u"DASHBOARD", None))
        self.account_overview_label.setText(QCoreApplication.translate("dreammachine", u"Account overview", None))
        self.api_cofiguration_label.setText(QCoreApplication.translate("dreammachine", u"API Configuration", None))
        self.api_key_label.setText(QCoreApplication.translate("dreammachine", u"API Key", None))
        self.connect_button.setText("")
        self.secret_key_label.setText(QCoreApplication.translate("dreammachine", u"Secret Key", None))
        self.account_pnl_label.setText(QCoreApplication.translate("dreammachine", u"24h Realized PnL", None))
        self.account_pnl_input_label.setText(QCoreApplication.translate("dreammachine", u"$34.54", None))
        self.available_balance_label.setText(QCoreApplication.translate("dreammachine", u"Available Balance", None))
        self.available_balance_input_label.setText(QCoreApplication.translate("dreammachine", u"$800.00", None))
        self.unrealized_pnl_label.setText(QCoreApplication.translate("dreammachine", u"Unrealized Pnl", None))
        self.unrealized_pnl_input_label.setText(QCoreApplication.translate("dreammachine", u"$200.00", None))
        self.total_balance_label.setText(QCoreApplication.translate("dreammachine", u"Total Balance", None))
        self.total_balance_input_label.setText(QCoreApplication.translate("dreammachine", u"$1000.00", None))
        self.strategies_label.setText(QCoreApplication.translate("dreammachine", u"STRATEGIES", None))
        self.manage_trading_strategies_label.setText(QCoreApplication.translate("dreammachine", u"Manage trading strategies", None))
        self.add_strategy_button.setText("")
        self.radioButton.setText("")
        self.label_18.setText(QCoreApplication.translate("dreammachine", u"BTC/USDT", None))
        self.label_26.setText(QCoreApplication.translate("dreammachine", u"20x", None))
        self.label_19.setText(QCoreApplication.translate("dreammachine", u"Isolated Long", None))
        self.label_24.setText(QCoreApplication.translate("dreammachine", u"Open Time", None))
        self.label_25.setText(QCoreApplication.translate("dreammachine", u"03/05/2025 02:42:43", None))
        self.label_20.setText(QCoreApplication.translate("dreammachine", u"Entry Price", None))
        self.label_21.setText(QCoreApplication.translate("dreammachine", u"1.0219 USDT", None))
        self.label_22.setText(QCoreApplication.translate("dreammachine", u"Position Size", None))
        self.label_23.setText(QCoreApplication.translate("dreammachine", u"800 ADA / 854 USDT", None))
        self.label_27.setText(QCoreApplication.translate("dreammachine", u"Liq. Price", None))
        self.label_28.setText(QCoreApplication.translate("dreammachine", u"0.9733 USDT", None))
        self.label_33.setText(QCoreApplication.translate("dreammachine", u"Margin Ratio", None))
        self.label_34.setText(QCoreApplication.translate("dreammachine", u"13.23%", None))
        self.label_29.setText(QCoreApplication.translate("dreammachine", u"Margin", None))
        self.label_30.setText(QCoreApplication.translate("dreammachine", u"1,045.44 USDT", None))
        self.label_31.setText(QCoreApplication.translate("dreammachine", u"PnL (ROI %)", None))
        self.label_32.setText(QCoreApplication.translate("dreammachine", u"+34.54 USDT (+3.45%)", None))
        self.operations_tabwidget.setTabText(self.operations_tabwidget.indexOf(self.h_positionsarea_widget), QCoreApplication.translate("dreammachine", u"Positions", None))
        self.radioButton_2.setText("")
        self.label_36.setText(QCoreApplication.translate("dreammachine", u"BTC/USDT", None))
        self.label_37.setText(QCoreApplication.translate("dreammachine", u"Limit Order", None))
        self.label_38.setText(QCoreApplication.translate("dreammachine", u"Close Long", None))
        self.label_39.setText(QCoreApplication.translate("dreammachine", u"Order Creation Time", None))
        self.label_40.setText(QCoreApplication.translate("dreammachine", u"03/05/2025 02:42:43", None))
        self.label_41.setText(QCoreApplication.translate("dreammachine", u"Target Price", None))
        self.label_42.setText(QCoreApplication.translate("dreammachine", u"1.0219 USDT", None))
        self.label_43.setText(QCoreApplication.translate("dreammachine", u"Amount", None))
        self.label_44.setText(QCoreApplication.translate("dreammachine", u"800 ADA / 854 USDT", None))
        self.label_45.setText(QCoreApplication.translate("dreammachine", u"Fill / Cancel Time", None))
        self.label_46.setText(QCoreApplication.translate("dreammachine", u"-", None))
        self.label_51.setText(QCoreApplication.translate("dreammachine", u"Status", None))
        self.label_52.setText(QCoreApplication.translate("dreammachine", u"Active", None))
        self.delete_order_button.setText("")
        self.operations_tabwidget.setTabText(self.operations_tabwidget.indexOf(self.h_ordersarea_widget), QCoreApplication.translate("dreammachine", u"Orders", None))
        self.activitylog_label.setText(QCoreApplication.translate("dreammachine", u"ACTIVITY LOG", None))
        self.recent_system_activity_and_events_label.setText(QCoreApplication.translate("dreammachine", u"Recent system activity and events", None))
        self.savelog_button.setText("")
        self.info_icon_button.setText("")
        self.label_53.setText(QCoreApplication.translate("dreammachine", u"API connection established with Binance", None))
        self.time_icon_button.setText("")
        self.label_50.setText(QCoreApplication.translate("dreammachine", u"2023-05-10 14:43:26", None))
        self.label_54.setText(QCoreApplication.translate("dreammachine", u"Info", None))
        self.status_label.setText("")
        self.label_3.setText(QCoreApplication.translate("dreammachine", u"open positions:", None))
        self.open_positions_input_label.setText(QCoreApplication.translate("dreammachine", u"-", None))
        self.time_label.setText(QCoreApplication.translate("dreammachine", u"03/12/205 08:17:59", None))
    # retranslateUi

