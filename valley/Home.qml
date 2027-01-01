import QtQuick

// The game and what is waiting today.
Shell {
    id: page

    readonly property var today: plugin?.values.today ?? ({})
    readonly property var photos: plugin?.values.photos ?? ({ files: [] })
    readonly property var species: plugin?.values.critters?.species ?? []
    readonly property int waiting: (today.villagers ?? []).filter(v => !v.gift).length
    readonly property int about: species.reduce((sum, one) => sum + one.colours.filter(c => c.state === "here" && !c.fed).length, 0)

    Grid {
        id: cards

        anchors.fill: parent
        columns: page.wide ? 3 : 1
        spacing: 16

        readonly property real cellWidth: (width - spacing * (columns - 1)) / columns
        readonly property real cellHeight: page.wide ? height : (height - spacing * 2) / 3

        Card {
            width: cards.cellWidth
            height: cards.cellHeight
            theme: page.skin
            title: page.status.running ? "Playing" : "Your valley"
            note: page.status.running ? page.status.minutes + " min" : ""

            Column {
                id: game

                anchors.fill: parent
                spacing: 12
                readonly property real tall: Math.min(104, (height - 2 * spacing - 40) / 2)

                Pill {
                    width: parent.width
                    height: game.tall
                    theme: page.skin
                    active: !page.status.running
                    enabled: !page.status.running && !page.status.busy
                    label: page.status.running ? "The game is running" : "Start the game"
                    onTapped: page.act("start")
                }

                Row {
                    spacing: 12

                    Pill {
                        width: (game.width - 12) / 2
                        height: game.tall
                        theme: page.skin
                        danger: true
                        holdSeconds: 1
                        enabled: !!page.status.running && !page.status.busy
                        label: "Hold to close"
                        onTapped: page.act("close")
                    }

                    Pill {
                        width: (game.width - 12) / 2
                        height: game.tall
                        theme: page.skin
                        holdSeconds: 1
                        enabled: !!page.status.running && !page.status.busy
                        label: "Hold to restart"
                        onTapped: page.act("restart")
                    }
                }

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 21
                    color: page.skin.soft
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                    text: page.status.note || (page.status.last ? "Last backup " + page.status.last : "No backup yet")
                }
            }
        }

        Card {
            width: cards.cellWidth
            height: cards.cellHeight
            theme: page.skin
            title: "Pictures"
            note: page.photos.files.length ? page.photos.files.length + " saved" : ""

            Rectangle {
                width: parent.width
                height: parent.height - take.height - 12
                radius: 16
                color: Qt.rgba(0, 0, 0, 0.3)

                Image {
                    anchors.fill: parent
                    anchors.margins: 4
                    source: page.photos.files[0] ?? ""
                    sourceSize.width: 900
                    fillMode: Image.PreserveAspectFit
                    asynchronous: true
                }

                Say {
                    anchors.centerIn: parent
                    visible: !page.photos.files.length
                    theme: page.skin
                    color: page.skin.soft
                    text: "Your pictures will show here"
                }

                MouseArea {
                    anchors.fill: parent
                    onClicked: pluginScreen.select("photos")
                }
            }

            Pill {
                id: take

                anchors.bottom: parent.bottom
                width: parent.width
                height: 88
                theme: page.skin
                active: !!page.status.running
                enabled: !!page.status.running && !page.status.busy
                label: "Take a picture"
                onTapped: page.act("shot")
            }
        }

        Card {
            width: cards.cellWidth
            height: cards.cellHeight
            theme: page.skin
            title: "Today"

            Column {
                id: list

                anchors.fill: parent
                spacing: 12
                readonly property real tall: Math.min(96, (height - 2 * spacing) / 3)

                Repeater {
                    model: [
                        { page: "today", label: (page.today.villagers ?? []).length
                            ? (page.waiting ? page.waiting + " still to gift" : "Everyone has a gift")
                            : "Choose your villagers" },
                        { page: "critters", label: page.species.length
                            ? page.about + " critters to feed now" : "Critter guide" },
                        { page: "backups", label: "Backups" }
                    ]

                    Pill {
                        required property var modelData

                        width: list.width
                        height: list.tall
                        theme: page.skin
                        label: modelData.label
                        onTapped: pluginScreen.select(modelData.page)
                    }
                }
            }
        }
    }
}
