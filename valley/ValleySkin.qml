import QtQuick
import "qrc:/qml/kit" as Kit

// The plugin's own look: a dusk sky, warm lantern gold and round lettering, all drawn for it.
Kit.Skin {
    property var plugin
    readonly property url picture: plugin?.settings.background ?? ""
    readonly property real shade: plugin?.settings.dim ?? 0.6 // how far her picture is darkened
    readonly property color edge: "#6e5fae"
    readonly property color soft: "#c9bdf0"
    readonly property color good: "#8fe3a8"
    readonly property FontLoader face: FontLoader { source: "fonts/Baloo2.ttf" }

    font: face.name
    background: "#171338"
    ink: "#fbf3e3"
    accent: "#ffcf6e"
    card: Qt.rgba(0.09, 0.07, 0.22, 0.82)
    corner: 28
    warning: "#ffb25c"
    danger: "#ff7b8a"
}
