import QtQuick

// Her pictures: a wall of them, one large, a slideshow, or one behind the pages.
Shell {
    id: page

    readonly property var files: plugin?.values.photos?.files ?? []
    property int open: -1 // the one shown large
    property bool playing: false

    function step(by) {
        open = (open + by + files.length) % files.length;
    }

    function play(from) {
        open = from;
        playing = true;
    }

    Card {
        anchors.fill: parent
        theme: page.skin
        title: "Pictures"
        note: page.files.length + " saved"

        GridView {
            id: wall

            width: parent.width
            height: parent.height - buttons.height - 12
            clip: true
            boundsBehavior: Flickable.StopAtBounds
            cellWidth: width / Math.max(1, Math.floor(width / 320))
            cellHeight: cellWidth * 0.6
            model: page.files.length

            delegate: Item {
                required property int index

                width: wall.cellWidth
                height: wall.cellHeight

                Rectangle {
                    anchors.fill: parent
                    anchors.margins: 5
                    radius: 14
                    color: Qt.rgba(0, 0, 0, 0.35)

                    Image {
                        anchors.fill: parent
                        anchors.margins: 4
                        source: page.files[index] ?? ""
                        sourceSize.width: 400
                        fillMode: Image.PreserveAspectCrop
                        asynchronous: true
                        clip: true
                    }

                    MouseArea {
                        anchors.fill: parent
                        onClicked: page.open = index
                    }
                }
            }
        }

        Say {
            anchors.centerIn: wall
            visible: !page.files.length
            theme: page.skin
            color: page.skin.soft
            text: "Take a picture while you play and it will show here"
        }

        Row {
            id: buttons

            anchors.bottom: parent.bottom
            spacing: 12

            Pill {
                width: 240
                theme: page.skin
                active: true
                enabled: page.files.length > 0
                label: "Slideshow"
                onTapped: page.play(0)
            }

            Pill {
                width: 300
                visible: String(page.skin.picture) !== ""
                theme: page.skin
                label: "Default background"
                onTapped: page.plugin.save("background", "")
            }

            Pill {
                width: 240
                visible: String(page.skin.picture) !== ""
                theme: page.skin
                label: "Darkness " + Math.round(page.skin.shade * 100) + "%"
                onTapped: page.plugin.save("dim", page.skin.shade >= 0.8 ? 0.3 : Math.round((page.skin.shade + 0.15) * 100) / 100)
            }
        }
    }

    over: Viewer {
        anchors.fill: parent
        gallery: page
        visible: page.open >= 0 && page.files.length > 0
    }
}
