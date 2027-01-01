import QtQuick

// Who she has talked to and gifted, and the chests. Ticked by hand.
Shell {
    id: page

    readonly property var today: plugin?.values.today ?? ({})
    readonly property var villagers: today.villagers ?? []
    readonly property var everyone: today.everyone ?? []
    readonly property var chosen: villagers.map(v => v.name)
    property bool choosing: false

    Grid {
        id: cards

        anchors.fill: parent
        columns: page.wide ? 2 : 1
        spacing: 16

        Card {
            width: page.wide ? cards.width - 416 : cards.width
            height: page.wide ? cards.height : cards.height - 396
            theme: page.skin
            title: page.choosing ? "Who lives in your valley?" : "Villagers"
            note: page.choosing ? "" : page.today.morning ? "new day in " + page.today.morning : ""

            GridView {
                id: grid

                width: parent.width
                height: parent.height - edit.height - 12
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                readonly property int across: Math.max(1, Math.floor(width / (page.choosing ? 270 : 330)))
                cellWidth: width / across
                cellHeight: page.choosing ? 78 : 142
                model: page.choosing ? page.everyone.length : page.villagers.length

                delegate: Item {
                    id: cell

                    required property int index
                    readonly property var who: page.villagers[index] ?? ({})
                    readonly property string name: page.choosing ? page.everyone[index] ?? "" : who.name ?? ""

                    width: grid.cellWidth
                    height: grid.cellHeight

                    Pill {
                        visible: page.choosing
                        width: parent.width - 10
                        height: 68
                        theme: page.skin
                        label: cell.name
                        active: page.chosen.indexOf(cell.name) >= 0
                        onTapped: page.act("villager", cell.name)
                    }

                    Rectangle {
                        visible: !page.choosing
                        width: parent.width - 10
                        height: parent.height - 10
                        radius: 22
                        color: Qt.rgba(1, 1, 1, 0.07)

                        Say {
                            x: 16
                            y: 2
                            width: parent.width - 32
                            theme: page.skin
                            size: 27
                            text: cell.name
                        }

                        Row {
                            x: 10
                            anchors.bottom: parent.bottom
                            anchors.bottomMargin: 10
                            spacing: 8

                            Repeater {
                                model: [["talk", "Talked"], ["gift", "Gifted"]]

                                Pill {
                                    required property var modelData

                                    width: (cell.width - 38) / 2
                                    height: 68
                                    theme: page.skin
                                    label: modelData[1]
                                    active: cell.who[modelData[0]] === true
                                    onTapped: page.act("tick", modelData[0] + ":" + cell.name)
                                }
                            }
                        }
                    }
                }
            }

            Say {
                anchors.centerIn: grid
                visible: grid.count === 0
                theme: page.skin
                color: page.skin.soft
                text: page.choosing ? "Waiting for the wiki's list of villagers"
                    : "Tap Choose villagers to start your list"
            }

            Pill {
                id: edit

                anchors.bottom: parent.bottom
                width: 300
                theme: page.skin
                label: page.choosing ? "Done" : "Choose villagers"
                active: page.choosing
                onTapped: page.choosing = !page.choosing
            }
        }

        Card {
            width: page.wide ? 400 : cards.width
            height: page.wide ? cards.height : 380
            theme: page.skin
            title: "Chests"

            Column {
                width: parent.width
                spacing: 12

                Repeater {
                    model: page.today.chests?.length ?? 0

                    Pill {
                        required property int index
                        readonly property var chest: page.today.chests?.[index] ?? ({})

                        width: parent.width
                        height: 92
                        theme: page.skin
                        label: (chest.name ?? "") + (chest.done ? " ✓" : "")
                        active: chest.done === true
                        onTapped: page.act("tick", "chest:" + chest.name)
                    }
                }

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 22
                    color: page.skin.soft
                    wrapMode: Text.WordWrap
                    maximumLineCount: 3
                    text: "Chests and critters start again in " + (page.today.midnight ?? "…")
                }
            }
        }
    }
}
