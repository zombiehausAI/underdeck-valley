import QtQuick

// Copies of the save, and putting one back.
Shell {
    id: page

    readonly property var copies: plugin?.values.backups ?? []
    property string picked: ""
    readonly property var chosen: copies.find(c => c.name === picked) ?? null

    function next(all, now) {
        return all[(all.indexOf(now) + 1) % all.length];
    }

    Grid {
        id: cards

        anchors.fill: parent
        columns: page.wide ? 2 : 1
        spacing: 16

        Card {
            width: page.wide ? cards.width - 496 : cards.width
            height: page.wide ? cards.height : cards.height - 476
            theme: page.skin
            title: "Backups"
            note: page.copies.length ? "tap one to choose it" : ""

            ListView {
                id: rows

                anchors.fill: parent
                clip: true
                spacing: 8
                boundsBehavior: Flickable.StopAtBounds
                model: page.copies.length

                delegate: Pill {
                    required property int index
                    readonly property var copy: page.copies[index] ?? ({})

                    width: rows.width
                    theme: page.skin
                    label: (copy.keep ? "★  " : "") + (copy.when ?? "") + "   ·   " + (copy.why ?? "") + "   ·   " + (copy.size ?? "")
                    active: copy.name === page.picked
                    onTapped: page.picked = copy.name
                }
            }

            Say {
                anchors.centerIn: parent
                visible: !page.copies.length
                theme: page.skin
                color: page.skin.soft
                text: page.status.found === false ? "No save folder yet. Start the game once, or set it under Folders."
                    : "No backups yet"
            }
        }

        Card {
            width: page.wide ? 480 : cards.width
            height: page.wide ? cards.height : 460
            theme: page.skin
            title: page.chosen ? "Chosen" : "Your save"

            Column {
                id: actions

                anchors.fill: parent
                spacing: 10
                readonly property real tall: Math.min(74, (height - 5 * spacing - 56) / 5)

                Pill {
                    width: parent.width
                    height: actions.tall
                    theme: page.skin
                    active: true
                    enabled: !page.status.running && !page.status.busy && page.status.found === true
                    label: page.status.running ? "Close the game to back up" : "Back up now"
                    onTapped: page.act("backup")
                }

                Row {
                    spacing: 10

                    Pill {
                        width: (actions.width - 10) * 0.64
                        height: actions.tall
                        theme: page.skin
                        danger: true
                        holdSeconds: 1.5
                        enabled: !!page.chosen && !page.status.running && !page.status.busy
                        label: "Hold to restore"
                        onTapped: page.act("restore", page.chosen.name)
                    }

                    Pill {
                        width: (actions.width - 10) * 0.36
                        height: actions.tall
                        theme: page.skin
                        enabled: !!page.chosen
                        label: page.chosen?.keep ? "Unstar" : "Star"
                        onTapped: page.act("keep", { name: page.chosen.name, keep: !page.chosen.keep })
                    }
                }

                Pill {
                    width: parent.width
                    height: actions.tall
                    theme: page.skin
                    label: "Automatic backups: " + (page.status.auto ? "on" : "off")
                    onTapped: page.plugin.save("autobackup", !page.status.auto)
                }

                Row {
                    spacing: 10

                    Pill {
                        width: (actions.width - 10) / 2
                        height: actions.tall
                        theme: page.skin
                        label: "Keep " + (page.status.keepmost ?? 30)
                        onTapped: page.plugin.save("keepmost", page.next([10, 30, 60, 100], page.status.keepmost ?? 30))
                    }

                    Pill {
                        width: (actions.width - 10) / 2
                        height: actions.tall
                        theme: page.skin
                        label: "Folders"
                        onTapped: pluginScreen.ask("settings:" + page.plugin.id)
                    }
                }

                Pill {
                    width: parent.width
                    height: actions.tall
                    theme: page.skin
                    label: page.status.breakminutes ? "Break reminder: every " + page.status.breakminutes + " min"
                        : "Break reminder: off"
                    onTapped: page.plugin.save("breakminutes", page.next([0, 30, 60, 90, 120], page.status.breakminutes ?? 0))
                }

                Say {
                    width: parent.width
                    theme: page.skin
                    size: 18
                    color: page.skin.soft
                    wrapMode: Text.WordWrap
                    maximumLineCount: 2
                    text: page.status.note || "Starred backups are never cleared away. The current save is backed up before a restore."
                }
            }
        }
    }
}
