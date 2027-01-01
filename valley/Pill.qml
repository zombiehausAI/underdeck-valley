import QtQuick
import "qrc:/qml/kit" as Kit

// A round button. With holdSeconds it must be held, as the kit's.
Kit.PadButton {
    implicitHeight: 72
    implicitWidth: 180
    radius: Math.min(height / 2, 36)
}
