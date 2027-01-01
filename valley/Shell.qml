import QtQuick
import "qrc:/qml/kit" as Kit

// What every page stands in: the sky or her own picture, the way out, the tabs and the widgets.
Item {
    id: shell

    property var plugin
    property var theme // the user's look; this plugin uses its own, below
    readonly property bool ownExit: true
    readonly property ValleySkin skin: ValleySkin { plugin: shell.plugin }
    readonly property bool wide: width >= height
    readonly property var status: plugin?.values.status ?? ({})
    default property alias content: area.data
    property alias over: above.data // covers everything, tabs and all

    function act(name, value) {
        plugin.action(name, value);
    }

    Rectangle {
        anchors.fill: parent
        color: shell.skin.background

        // The drawing is wide; a tall screen gets its colours without stretching it.
        Rectangle {
            anchors.fill: parent
            visible: !shell.wide
            gradient: Gradient {
                GradientStop { position: 0; color: shell.skin.background }
                GradientStop { position: 1; color: "#453672" }
            }
        }

        Image {
            anchors.fill: parent
            visible: shell.wide
            source: Qt.resolvedUrl("images/dusk.svg")
            sourceSize: Qt.size(2560, 720)
            fillMode: Image.PreserveAspectCrop
            verticalAlignment: Image.AlignBottom
        }

        Image {
            id: own

            anchors.fill: parent
            source: shell.skin.picture
            sourceSize.width: 2560
            fillMode: Image.PreserveAspectCrop
            asynchronous: true
        }

        Rectangle {
            anchors.fill: parent
            visible: own.status === Image.Ready
            color: "#0b0920"
            opacity: shell.skin.shade
        }

        Fireflies {
            anchors.fill: parent
        }
    }

    Kit.ExitButton {
        id: exit

        x: 16
        y: 12
        theme: shell.skin
    }

    // One row beside the way out, or two rows under it on a tall screen.
    Grid {
        id: tabs

        readonly property int count: shell.plugin?.pages.length ?? 0

        x: shell.wide ? exit.x + exit.width + 16 : 16
        y: shell.wide ? 12 : exit.y + exit.height + 12
        columns: shell.wide ? Math.max(1, count) : 3
        spacing: 12

        Repeater {
            model: tabs.count

            Pill {
                required property int index
                readonly property var sheet: shell.plugin?.pages[index] ?? ({})

                width: shell.wide ? 150 : (shell.width - 56) / 3
                height: 72
                theme: shell.skin
                label: sheet.name ?? ""
                active: pluginScreen.page === sheet.id
                onTapped: pluginScreen.select(sheet.id)
            }
        }
    }

    Kit.WidgetTray {
        id: tray

        theme: shell.skin
        plugin: shell.plugin
        visible: shell.plugin?.widgets.length > 0
        width: shell.wide ? (visible ? 480 : 0) : shell.width - 32
        height: shell.wide ? shell.height - 112 : (visible ? 420 : 0)
        x: shell.wide ? shell.width - (visible ? width + 16 : 0) : 16
        y: shell.height - height - (visible ? 16 : 0)
    }

    Item {
        id: area

        x: 16
        y: tabs.y + tabs.height + 16
        width: (shell.wide ? tray.x : shell.width) - 32
        height: (shell.wide ? shell.height : tray.y) - y - 16
    }

    Item {
        id: above

        anchors.fill: parent
    }
}
