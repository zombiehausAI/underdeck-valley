import QtQuick

// Search the community wiki with a keyboard on the deck, so the game keeps the real one.
Shell {
    id: page

    readonly property var found: plugin?.values.wiki ?? ({ state: "idle", matches: [] })

    Grid {
        id: cards

        anchors.fill: parent
        columns: page.wide ? 2 : 1
        spacing: 16

        readonly property real cellWidth: page.wide ? (width - spacing) / 2 : width
        readonly property real cellHeight: page.wide ? height : (height - spacing) / 2

        Card {
            width: cards.cellWidth
            height: cards.cellHeight
            theme: page.skin
            title: "Look up"

            Typist {
                id: keyboard

                width: parent.width
                theme: page.skin
                keyHeight: Math.min(78, (parent.height - 32) / 5)
                onSearch: page.act("search", text)
            }
        }

        Card {
            width: cards.cellWidth
            height: cards.cellHeight
            theme: page.skin
            title: page.found.title ?? "The wiki"

            ListView {
                id: others

                width: parent.width
                height: (page.found.matches?.length ?? 0) > 1 ? 60 : 0
                orientation: ListView.Horizontal
                spacing: 8
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                model: page.found.matches?.length ?? 0

                delegate: Pill {
                    required property int index
                    readonly property string name: page.found.matches?.[index] ?? ""

                    width: 260
                    height: 60
                    theme: page.skin
                    label: name
                    active: name === page.found.title
                    onTapped: page.act("open", name)
                }
            }

            Flickable {
                id: words

                anchors.top: others.bottom
                anchors.topMargin: 10
                anchors.bottom: credit.top
                width: parent.width
                contentHeight: body.height
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                onContentHeightChanged: contentY = 0

                Column {
                    id: body

                    width: parent.width
                    spacing: 6

                    Repeater {
                        model: page.found.facts?.length ?? 0

                        Say {
                            required property int index

                            width: body.width
                            theme: page.skin
                            color: page.skin.good
                            wrapMode: Text.WordWrap
                            text: (page.found.facts?.[index]?.[0] ?? "") + ": " + (page.found.facts?.[index]?.[1] ?? "")
                        }
                    }

                    Say {
                        width: parent.width
                        theme: page.skin
                        size: 24
                        wrapMode: Text.WordWrap
                        text: ({ idle: "Type a recipe, a villager or an item.", busy: "Looking…",
                                none: "The wiki has no such page.", failed: "The wiki did not answer. Try again in a little while." })[page.found.state]
                            ?? page.found.text ?? ""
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
                text: "From dreamlightvalleywiki.com, CC BY-NC-SA."
            }
        }
    }
}
