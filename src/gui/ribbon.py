# Taken over from COYPU Speed (ribbon.py). Feeder has undo and redo in the header, captions without a
# language file so far and no series buttons.
# Ribbon of the main window: one row of the logo, the tabs and the command field, one row of commands
from PySide6.QtCore import QEvent, QSize, Qt, Signal
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QScrollArea, QSizePolicy, QStackedWidget,
                               QTabBar, QToolButton, QVBoxLayout, QWidget)

from gui import design_look, icons

# Icon size of the commands
RIBBON_ICON_SIZE = QSize(20, 20)

# Pixels scrolled per wheel notch or per overflow arrow click
RIBBON_SCROLL_STEP = 80

# Dynamic property marking a command of the ribbon, icon above its name
RIBBON_BUTTON_PROPERTY = "ribbonCommand"

HEADER_HEIGHT = 44
COMMAND_ROW_HEIGHT = 66
LOGO_SIZE = 28
COMMAND_FIELD_WIDTH = 236
COMMAND_FIELD_MIN_WIDTH = 110


# Give a tool button the form of a command, icon on top and the name in one line below it
def formCommand(button, isMain=False):
    button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextUnderIcon)
    button.setIconSize(RIBBON_ICON_SIZE)
    button.setProperty(RIBBON_BUTTON_PROPERTY, True)
    button.setProperty("primary", isMain)
    button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
    return button


class RibbonPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.captions = []
        self.focusOrder = []
        self.pageLayout = QHBoxLayout(self)
        self.pageLayout.setContentsMargins(8, 4, 4, 4)
        self.pageLayout.setSpacing(1)
        self.pageLayout.setAlignment(Qt.AlignmentFlag.AlignLeft)

    # Command of the row. The short caption stands on the button, the full name in its tooltip
    def addAction(self, action, shortText=None, mainIcon=None):
        button = QToolButton()
        button.setDefaultAction(action)
        formCommand(button, mainIcon is not None)
        button.mainIcon = mainIcon
        if action.menu() is not None:
            button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.pageLayout.addWidget(button)
        self.captions.append((button, action, shortText))
        self.applyCaption(button, action, shortText)
        # Any change of the action, such as a new icon, would put its full name back on the button
        action.changed.connect(lambda: self.restoreCaption(button, action, shortText))
        self.enterFocusOrder(button)
        return button

    # Command that opens a menu, its caption and icon belong to the button alone
    def addMenu(self, button, mainIcon=None):
        formCommand(button, mainIcon is not None)
        button.mainIcon = mainIcon
        button.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)
        self.pageLayout.addWidget(button)
        self.captions.append((button, None, None))
        self.applyCaption(button, None, None)
        self.enterFocusOrder(button)
        return button

    def addSeparator(self):
        separator = QFrame()
        separator.setProperty("ribbonSeparator", True)
        separator.setFixedWidth(1)
        self.pageLayout.addSpacing(3)
        self.pageLayout.addWidget(separator)
        self.pageLayout.addSpacing(3)

    def restoreCaption(self, button, action, shortText):
        try:
            self.applyCaption(button, action, shortText)
        except RuntimeError:
            # Actions still report changes while the window is being closed
            return

    def applyCaption(self, button, action, shortText):
        fullText = action.text() if action is not None else button.text()
        shortText = shortText or fullText
        button.setText(shortText)
        # The filled button needs its icon in the colour of its text
        if button.mainIcon:
            button.setIcon(icons.makeIconOnFill(button.mainIcon))
        if action is not None:
            tip = action.toolTip() or fullText
            shortcut = action.shortcut().toString() if not action.shortcut().isEmpty() else ""
            button.setToolTip(f"{tip} ({shortcut})" if shortcut else tip)
        button.setAccessibleName(fullText or shortText)

    # Tab enters the row once, the arrows move inside it
    def enterFocusOrder(self, widget):
        self.focusOrder.append(widget)
        widget.setFocusPolicy(Qt.FocusPolicy.TabFocus if len(self.focusOrder) == 1 else Qt.FocusPolicy.ClickFocus)
        widget.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Type.KeyPress and event.key() in (Qt.Key.Key_Left, Qt.Key.Key_Right):
            self.moveFocus(watched, -1 if event.key() == Qt.Key.Key_Left else 1)
            return True
        if event.type() == QEvent.Type.EnabledChange:
            self.keepEntry()
        return super().eventFilter(watched, event)

    # Tab must find a command that is on, the one it entered last may be off by now
    def keepEntry(self):
        entry = [w for w in self.focusOrder if w.focusPolicy() == Qt.FocusPolicy.TabFocus]
        if entry and entry[0].isEnabled():
            return
        for widget in self.focusOrder:
            if widget.isEnabled():
                for old in entry:
                    old.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
                widget.setFocusPolicy(Qt.FocusPolicy.TabFocus)
                return

    def moveFocus(self, widget, step):
        index = self.focusOrder.index(widget) + step
        while 0 <= index < len(self.focusOrder):
            target = self.focusOrder[index]
            if target.isEnabled():
                widget.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
                target.setFocusPolicy(Qt.FocusPolicy.TabFocus)
                target.setFocus(Qt.FocusReason.TabFocusReason)
                return
            index += step


class RibbonPageContainer(QWidget):
    def __init__(self, page, parent=None):
        super().__init__(parent)

        self.page = page

        outerLayout = QHBoxLayout(self)
        outerLayout.setContentsMargins(0, 0, 0, 0)
        outerLayout.setSpacing(0)

        self.scrollArea = QScrollArea()
        self.scrollArea.setWidgetResizable(True)
        self.scrollArea.setFrameShape(QFrame.Shape.NoFrame)
        self.scrollArea.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scrollArea.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scrollArea.setWidget(page)
        self.scrollArea.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.scrollArea.viewport().installEventFilter(self)

        self.leftArrowButton = QToolButton()
        self.leftArrowButton.setArrowType(Qt.ArrowType.LeftArrow)
        self.leftArrowButton.setAutoRepeat(True)
        self.leftArrowButton.clicked.connect(self.scrollLeft)

        self.rightArrowButton = QToolButton()
        self.rightArrowButton.setArrowType(Qt.ArrowType.RightArrow)
        self.rightArrowButton.setAutoRepeat(True)
        self.rightArrowButton.clicked.connect(self.scrollRight)

        outerLayout.addWidget(self.leftArrowButton)
        outerLayout.addWidget(self.scrollArea, 1)
        outerLayout.addWidget(self.rightArrowButton)

        self.scrollArea.horizontalScrollBar().valueChanged.connect(self.updateArrowState)
        self.scrollArea.horizontalScrollBar().rangeChanged.connect(self.updateArrowState)
        self.updateArrowState()

    def scrollLeft(self):
        bar = self.scrollArea.horizontalScrollBar()
        bar.setValue(bar.value() - RIBBON_SCROLL_STEP)

    def scrollRight(self):
        bar = self.scrollArea.horizontalScrollBar()
        bar.setValue(bar.value() + RIBBON_SCROLL_STEP)

    # Hide both arrows once the page fits, disable whichever side is exhausted otherwise
    def updateArrowState(self, *_args):
        bar = self.scrollArea.horizontalScrollBar()
        hasOverflow = bar.maximum() > 0
        self.leftArrowButton.setVisible(hasOverflow)
        self.rightArrowButton.setVisible(hasOverflow)
        self.leftArrowButton.setEnabled(bar.value() > bar.minimum())
        self.rightArrowButton.setEnabled(bar.value() < bar.maximum())

    # Translate a Shift+Wheel or a horizontal tilt wheel into ribbon scrolling
    def eventFilter(self, watched, event):
        if watched is self.scrollArea.viewport() and event.type() == QEvent.Type.Wheel:
            tiltDelta = event.angleDelta().x()
            if tiltDelta:
                bar = self.scrollArea.horizontalScrollBar()
                bar.setValue(bar.value() - tiltDelta)
                return True
            if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                bar = self.scrollArea.horizontalScrollBar()
                bar.setValue(bar.value() - event.angleDelta().y())
                return True
        return super().eventFilter(watched, event)

    # Re-evaluate overflow whenever the window (and therefore the ribbon) is resized
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.updateArrowState()


class ProjectNameLabel(QLabel):
    # Name of the project, shortened in the middle when the row has no room for all of it
    def __init__(self, parent=None):
        super().__init__(parent)
        self.fullText = ""
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        self.setProperty("soft", True)

    def setFullText(self, text):
        self.fullText = text
        self.setToolTip(text)
        self.elide()

    def elide(self):
        self.setText(self.fontMetrics().elidedText(self.fullText, Qt.TextElideMode.ElideMiddle, self.width()))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.elide()


class RibbonBar(QWidget):
    currentPageChanged = Signal(str)

    def __init__(self, commandField, lookButton, historyActions=(), parent=None):
        super().__init__(parent)
        self.setObjectName("ribbonBar")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.commandField = commandField
        self.pages = {}
        self.pageKeys = []
        self.lookButton = formCommand(lookButton)
        self.lookButton.setPopupMode(QToolButton.ToolButtonPopupMode.InstantPopup)

        rootLayout = QVBoxLayout(self)
        rootLayout.setContentsMargins(0, 0, 0, 0)
        rootLayout.setSpacing(0)

        header = QWidget()
        header.setFixedHeight(HEADER_HEIGHT)
        headerLayout = QHBoxLayout(header)
        headerLayout.setContentsMargins(14, 0, 14, 0)
        headerLayout.setSpacing(10)
        self.logoLabel = QLabel()
        self.logoLabel.setFixedSize(LOGO_SIZE, LOGO_SIZE)
        self.nameLabel = QLabel("<b>COYPU</b> Feeder")
        self.nameLabel.setProperty("appName", True)
        self.tabBar = QTabBar()
        self.tabBar.setExpanding(False)
        self.tabBar.setUsesScrollButtons(False)
        self.tabBar.setElideMode(Qt.TextElideMode.ElideNone)
        self.projectLabel = ProjectNameLabel()
        headerLayout.addWidget(self.logoLabel)
        headerLayout.addWidget(self.nameLabel)
        headerLayout.addWidget(self.tabBar, 0, Qt.AlignmentFlag.AlignBottom)
        headerLayout.addWidget(self.projectLabel, 1)
        self.historyButtons = []
        for action in historyActions:
            button = QToolButton()
            button.setDefaultAction(action)
            button.setProperty("square", True)
            button.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonIconOnly)
            button.setIconSize(RIBBON_ICON_SIZE)
            headerLayout.addWidget(button)
            self.historyButtons.append(button)
        headerLayout.addWidget(commandField)
        rootLayout.addWidget(header)

        commandRow = QWidget()
        commandRow.setObjectName("ribbonRow")
        commandRow.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        commandRow.setFixedHeight(COMMAND_ROW_HEIGHT)
        rowLayout = QHBoxLayout(commandRow)
        rowLayout.setContentsMargins(0, 0, 8, 1)
        rowLayout.setSpacing(0)
        self.pageStack = QStackedWidget()
        rowLayout.addWidget(self.pageStack, 1)
        lookHost = QVBoxLayout()
        lookHost.setContentsMargins(4, 4, 0, 4)
        lookHost.addWidget(self.lookButton)
        rowLayout.addLayout(lookHost)
        rootLayout.addWidget(commandRow)

        self.tabBar.currentChanged.connect(self.onTabChanged)
        self.applyTheme()

    def onTabChanged(self, index):
        self.pageStack.setCurrentIndex(index)
        self.tabBar.updateGeometry()
        if 0 <= index < len(self.pageKeys):
            self.currentPageChanged.emit(self.pageKeys[index])

    # Register a new ribbon tab and return its page for populating
    def addPage(self, pageKey, title):
        page = RibbonPage()
        self.pages[pageKey] = page
        self.pageKeys.append(pageKey)
        self.pageStack.addWidget(RibbonPageContainer(page))
        self.tabBar.addTab(title)
        return page

    # Tab goes from the tabs to the field, over the commands and ends at the look
    def orderFocus(self):
        chain = [self.tabBar, *self.historyButtons, self.commandField]
        for page in self.pages.values():
            chain.extend(page.focusOrder)
        chain.append(self.lookButton)
        for first, second in zip(chain, chain[1:]):
            QWidget.setTabOrder(first, second)

    # Retrieve a previously created page by its key
    def page(self, pageKey):
        return self.pages.get(pageKey)

    def setCurrentPage(self, pageKey):
        if pageKey in self.pageKeys:
            self.tabBar.setCurrentIndex(self.pageKeys.index(pageKey))

    def currentPageKey(self):
        return self.pageKeys[self.tabBar.currentIndex()]

    def setProjectName(self, text):
        self.projectLabel.setFullText(text)

    # In a narrow window the field gives way before the tabs do
    def fitHeader(self):
        # The tab bar keeps the width of the former texts unless it is told to measure again
        self.tabBar.updateGeometry()
        taken = LOGO_SIZE + self.nameLabel.sizeHint().width() + self.tabBar.sizeHint().width() + 80
        taken += sum(button.sizeHint().width() + 10 for button in self.historyButtons)
        # Scroll buttons take the room of the last tab, so they are there only when the tabs do not fit
        self.tabBar.setUsesScrollButtons(self.width() - taken < COMMAND_FIELD_MIN_WIDTH)
        self.commandField.setFixedWidth(max(COMMAND_FIELD_MIN_WIDTH, min(COMMAND_FIELD_WIDTH, self.width() - taken)))

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fitHeader()

    def showEvent(self, event):
        super().showEvent(event)
        self.fitHeader()

    # The logo has a drawing of its own for a dark ground, the main buttons an icon of their own
    def applyTheme(self):
        for page in self.pages.values():
            for button, action, shortText in page.captions:
                page.applyCaption(button, action, shortText)
        self.lookButton.setIcon(icons.makeIcon("themeAuto"))
        self.logoLabel.setPixmap(design_look.logoPixmap(LOGO_SIZE, self.devicePixelRatioF()))
