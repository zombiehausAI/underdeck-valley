import QtQuick

// One picture over the whole screen. Playing, it moves on by itself and crossfades.
Rectangle {
    id: viewer

    required property var gallery
    readonly property var skin: gallery.skin
    readonly property string current: gallery.files[Math.min(gallery.open, gallery.files.length - 1)] ?? ""
    readonly property int seconds: gallery.plugin?.settings.interval ?? 10
    readonly property bool shuffle: gallery.plugin?.settings.shuffle ?? false
    property bool bare: false // the buttons are put away while a slideshow runs
    property bool first: true // which of the two pictures is in front

    function close() {
        gallery.playing = false;
        gallery.open = -1;
    }

    function advance() {
        const count = gallery.files.length;
        if (shuffle && count > 1)
            gallery.step(1 + Math.floor(Math.random() * (count - 1)));
        else
            gallery.step(1);
    }

    // The picture behind loads first, then the two change places.
    function show() {
        const back = first ? two : one;
        if (back.source == current && back.status === Image.Ready)
            first = !first;
        else
            back.source = current;
    }

    color: "#08061a"
    onCurrentChanged: if (visible) show()
    onVisibleChanged: if (visible) show()
    Connections {
        target: viewer.gallery
        function onPlayingChanged() {
            viewer.bare = viewer.gallery.playing;
        }
    }

    MouseArea {
        anchors.fill: parent
        onClicked: viewer.bare = !viewer.bare
    }

    component Picture: Image {
        required property bool front

        anchors.fill: parent
        sourceSize.width: 2560
        fillMode: Image.PreserveAspectFit
        asynchronous: true
        opacity: front ? 1 : 0
        onStatusChanged: if (status === Image.Ready && !front && source == viewer.current) viewer.first = !viewer.first

        Behavior on opacity { NumberAnimation { duration: 900; easing.type: Easing.InOutQuad } }
    }

    Picture {
        id: one

        front: viewer.first
    }

    Picture {
        id: two

        front: !viewer.first
    }

    Timer {
        interval: viewer.seconds * 1000
        running: viewer.visible && viewer.gallery.playing
        repeat: true
        onTriggered: viewer.advance()
    }

    // A dark bar, so the buttons read over a bright picture.
    Rectangle {
        visible: buttons.visible
        anchors.bottom: parent.bottom
        width: parent.width
        height: buttons.height * buttons.scale + 40
        color: Qt.rgba(0.03, 0.02, 0.1, 0.75)
    }

    Row {
        id: buttons

        visible: !viewer.bare
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: 20
        spacing: 12
        scale: Math.min(1, (viewer.width - 32) / Math.max(1, width))
        transformOrigin: Item.Bottom

        Pill { width: 110; theme: viewer.skin; label: "‹"; onTapped: viewer.gallery.step(-1) }
        Pill {
            theme: viewer.skin
            active: viewer.gallery.playing
            label: viewer.gallery.playing ? "Pause" : "Slideshow"
            onTapped: viewer.gallery.playing = !viewer.gallery.playing
        }
        Pill { width: 110; theme: viewer.skin; label: "›"; onTapped: viewer.advance() }
        Pill {
            theme: viewer.skin
            label: "Every " + viewer.seconds + " s"
            onTapped: viewer.gallery.plugin.save("interval", [5, 10, 20, 60][([5, 10, 20, 60].indexOf(viewer.seconds) + 1) % 4])
        }
        Pill {
            theme: viewer.skin
            active: viewer.shuffle
            label: "Shuffle"
            onTapped: viewer.gallery.plugin.save("shuffle", !viewer.shuffle)
        }
        Pill {
            width: 280
            theme: viewer.skin
            active: String(viewer.skin.picture) === viewer.current
            label: "Use as background"
            onTapped: viewer.gallery.plugin.save("background", viewer.current)
        }
        Pill { theme: viewer.skin; label: "Close"; onTapped: viewer.close() }
    }
}
