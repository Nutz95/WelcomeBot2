#Requires -Version 5.1
# Dot-source after Import-DotEnv. Camera MQTT must target the Pi LAN/Wi-Fi IP.

function Resolve-MaixCamMqttHost {
    <#
    .SYNOPSIS
      Broker IP the MaixCam should publish to. Never uses loopback.
    #>
    $explicit = $env:WELCOMEBOT_CAM_MQTT_HOST
    if ($explicit -and $explicit -notin @("127.0.0.1", "localhost")) {
        return $explicit
    }
    $rpiHost = $env:WELCOMEBOT_RPI_HOST
    if ($rpiHost -and $rpiHost -notin @("127.0.0.1", "localhost")) {
        return $rpiHost
    }
    throw "Set WELCOMEBOT_RPI_HOST or WELCOMEBOT_CAM_MQTT_HOST so the camera can reach Mosquitto."
}
