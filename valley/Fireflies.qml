import QtQuick

// A few slow lights.
Item {
    id: flies

    Repeater {
        model: 14

        Rectangle {
            id: fly

            required property int index
            readonly property real homeX: ((index * 389) % 997) / 997 * flies.width
            readonly property real homeY: flies.height * (0.45 + ((index * 211) % 500) / 1000)

            x: homeX
            y: homeY
            width: 6 + index % 3 * 2
            height: width
            radius: width / 2
            color: "#ffe39a"
            opacity: 0

            SequentialAnimation on opacity {
                loops: Animation.Infinite
                PauseAnimation { duration: fly.index * 420 }
                NumberAnimation { to: 0.85; duration: 1800; easing.type: Easing.InOutSine }
                NumberAnimation { to: 0; duration: 2200; easing.type: Easing.InOutSine }
            }
            SequentialAnimation on y {
                loops: Animation.Infinite
                NumberAnimation { to: fly.homeY - 34; duration: 5200 + fly.index * 230; easing.type: Easing.InOutSine }
                NumberAnimation { to: fly.homeY; duration: 5200 + fly.index * 230; easing.type: Easing.InOutSine }
            }
        }
    }
}
