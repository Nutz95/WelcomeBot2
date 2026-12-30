"""COCO-17 bone tables shared by the wire overlay and the filled silhouette."""

from welcomebot.bone_link import BoneLink

FACE_BONES = [
    BoneLink(0, 1),
    BoneLink(0, 2),
    BoneLink(1, 3),
    BoneLink(2, 4),
]
BODY_BONES = [
    BoneLink(5, 6),
    BoneLink(5, 7),
    BoneLink(7, 9),
    BoneLink(6, 8),
    BoneLink(8, 10),
    BoneLink(5, 11),
    BoneLink(6, 12),
    BoneLink(11, 12),
    BoneLink(11, 13),
    BoneLink(13, 15),
    BoneLink(12, 14),
    BoneLink(14, 16),
]
WIRE_BONES = FACE_BONES + BODY_BONES
