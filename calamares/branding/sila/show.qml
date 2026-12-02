import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation
    Timer {
        interval: 8000
        running: true
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#12161B"
            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.78
                Text {
                    text: "Sila Linux"
                    color: "#E5E9F0"
                    font.pixelSize: 28
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Built on Debian Stable for everyday personal computing — balanced, smooth, and reliable."
                    color: "#9AA5B4"
                    font.pixelSize: 15
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#12161B"
            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.78
                Text {
                    text: "Ready on First Boot"
                    color: "#3EA3A3"
                    font.pixelSize: 24
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Use Sila Welcome Hub to pick your browser, terminal, software packs, and install official drivers in one click."
                    color: "#9AA5B4"
                    font.pixelSize: 15
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#12161B"
            Column {
                anchors.centerIn: parent
                spacing: 16
                width: parent.width * 0.78
                Text {
                    text: "Quiet Recovery"
                    color: "#E5E9F0"
                    font.pixelSize: 24
                    font.bold: true
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
                Text {
                    text: "Btrfs snapshots keep your last 3 system updates safe in the boot menu — no popups, no wasted disk space."
                    color: "#9AA5B4"
                    font.pixelSize: 15
                    wrapMode: Text.WordWrap
                    horizontalAlignment: Text.AlignHCenter
                    width: parent.width
                }
            }
        }
    }
}
