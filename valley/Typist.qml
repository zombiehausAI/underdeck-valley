import QtQuick

// A keyboard drawn on the page, so searching never takes the real one from the game.
Column {
    id: keys

    required property var theme
    property string text: ""
    property real keyHeight: 72
    signal search()

    spacing: 8

    Rectangle {
        width: keys.width
        height: keys.keyHeight
        radius: 8
        color: keys.theme.card
        border.width: 2
        border.color: Qt.alpha(keys.theme.accent, 0.6)

        Text {
            anchors.fill: parent
            anchors.margins: 16
            verticalAlignment: Text.AlignVCenter
            elide: Text.ElideLeft
            textFormat: Text.PlainText
            text: keys.text || "Search the wiki"
            color: keys.text ? keys.theme.ink : keys.theme.dim
            font.family: keys.theme.font
            font.pixelSize: 28 * (look.textScale ?? 1)
        }
    }

    Repeater {
        model: ["qwertyuiop", "asdfghjkl'", "zxcvbnm-"]

        Row {
            id: line

            required property string modelData

            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 6

            Repeater {
                model: line.modelData.split("")

                Pill {
                    required property string modelData

                    implicitWidth: (keys.width - 54) / 10
                    implicitHeight: keys.keyHeight
                    theme: keys.theme
                    label: modelData
                    onTapped: keys.text = (keys.text + modelData).slice(0, 60)
                }
            }
        }
    }

    Row {
        spacing: 6

        Repeater {
            model: [["Clear", 2], ["Space", 4], ["⌫", 2], ["Search", 2]]

            Pill {
                required property var modelData

                implicitWidth: (keys.width - 18) * modelData[1] / 10
                implicitHeight: keys.keyHeight
                theme: keys.theme
                label: modelData[0]
                onTapped: {
                    if (modelData[0] === "Clear")
                        keys.text = "";
                    else if (modelData[0] === "Space")
                        keys.text += " ";
                    else if (modelData[0] === "⌫")
                        keys.text = keys.text.slice(0, -1);
                    else
                        keys.search();
                }
            }
        }
    }
}
