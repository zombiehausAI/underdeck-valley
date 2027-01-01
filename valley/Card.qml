import QtQuick

// A soft panel with a heading. What is put inside fills the room under it.
Rectangle {
    id: card

    required property var theme
    property string title: ""
    property string note: ""
    default property alias content: inside.data

    radius: theme.corner
    color: theme.card
    border.width: 2
    border.color: Qt.alpha(theme.edge, 0.55)

    Say {
        id: heading

        x: 24
        y: 10
        width: Math.min(implicitWidth, card.width - 48)
        theme: card.theme
        size: 34
        color: card.theme.accent
        text: card.title
        font.weight: Font.Bold
    }

    Say {
        anchors.left: heading.right
        anchors.leftMargin: 16
        anchors.right: parent.right
        anchors.rightMargin: 24
        anchors.baseline: heading.baseline
        horizontalAlignment: Text.AlignRight
        theme: card.theme
        size: 22
        color: card.theme.soft
        text: card.note
    }

    Item {
        id: inside

        anchors.fill: parent
        anchors.margins: 20
        anchors.topMargin: card.title ? 74 : 20
        clip: true
    }
}
