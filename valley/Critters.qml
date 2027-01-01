import QtQuick

// Who is about now, what they like, and which have been fed.
Shell {
    id: page

    readonly property var critters: plugin?.values.critters ?? ({ state: "busy", species: [] })
    readonly property var species: critters.species ?? []
    property string picked: ""
    readonly property var one: species.find(s => s.name === picked) ?? species[0] ?? ({})
    readonly property var colours: one.colours ?? []

    Grid {
        id: cards

        anchors.fill: parent
        columns: page.wide ? 2 : 1
        spacing: 16

        Card {
            width: page.wide ? 420 : cards.width
            height: page.wide ? cards.height : 420
            theme: page.skin
            title: "Critters"
            note: "about now"

            ListView {
                id: names

                anchors.fill: parent
                clip: true
                spacing: 8
                boundsBehavior: Flickable.StopAtBounds
                model: page.species.length

                delegate: Pill {
                    required property int index
                    readonly property var entry: page.species[index] ?? ({})

                    width: names.width
                    theme: page.skin
                    label: (entry.name ?? "") + (entry.here ? "  ·  " + entry.here : "")
                    active: entry.name === page.one.name
                    opacity: entry.here || active ? 1 : 0.55
                    onTapped: page.picked = entry.name
                }
            }
        }

        Card {
            width: page.wide ? cards.width - 436 : cards.width
            height: page.wide ? cards.height : cards.height - 436
            theme: page.skin
            title: page.one.name ?? "Critter guide"
            note: page.one.place ?? ""

            Say {
                anchors.centerIn: parent
                visible: !page.species.length
                theme: page.skin
                color: page.skin.soft
                text: page.critters.state === "failed" ? "The wiki did not answer. It will be asked again in a few minutes."
                    : "Fetching the guide from the wiki…"
            }

            Column {
                id: about

                width: parent.width
                spacing: 4
                visible: page.species.length > 0

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 30
                    color: page.skin.good
                    text: "Loves: " + (page.one.favourite ?? "")
                }

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 22
                    text: "Likes: " + (page.one.liked ?? "")
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                }

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 22
                    color: page.skin.soft
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                    text: page.one.method ?? ""
                }
            }

            GridView {
                id: grid

                anchors.top: about.bottom
                anchors.topMargin: 10
                anchors.bottom: credit.top
                width: parent.width
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                readonly property int across: Math.max(1, Math.floor(width / 360))
                cellWidth: width / across
                cellHeight: 96
                model: page.colours.length

                delegate: Item {
                    required property int index
                    readonly property var colour: page.colours[index] ?? ({})

                    width: grid.cellWidth
                    height: grid.cellHeight

                    Pill {
                        width: parent.width - 10
                        height: 86
                        theme: page.skin
                        active: colour.fed === true
                        opacity: colour.state === "away" && !colour.fed ? 0.45 : 1
                        label: (colour.name ?? "") + "\n" + (colour.fed ? "Fed ✓"
                            : colour.state === "here" ? "Here " + colour.note
                            : colour.state === "later" ? "Comes " + colour.note : "Not today")
                            + (colour.favourite ? " · " + colour.favourite : "")
                        onTapped: page.act("tick", "fed:" + colour.name)
                    }
                }
            }

            Say {
                id: credit

                anchors.bottom: parent.bottom
                width: parent.width
                theme: page.skin
                size: 17
                color: page.skin.soft
                wrapMode: Text.WordWrap
                maximumLineCount: 2
                text: "Tap a critter once you have fed it. Facts from dreamlightvalleywiki.com, CC BY-NC-SA."
            }
        }
    }
}
