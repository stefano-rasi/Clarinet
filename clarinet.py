from functools import cached_property

import cadquery as cq

class BaroqueClarinet:
    LENGTH = 400

    BORE_DIAMETER = 13.5

    WALL_THICKNESS = 1.5

    JOINT_LENGTH = 16
    JOINT_THICKNESS = 1.5

    THUMB_HOLE_POSITION = 121

    TONE_HOLE_DIAMETER = 6
    TONE_HOLE_POSITIONS = (140, 163, 192, 227, 270, 289, 335)

    JOINT_CLEARANCE = 0.05
    MOUTHPIECE_CLEARANCE = 0.1

    BODY_SPLIT_AFTER_HOLE = 3

    MOUTHPIECE_TENON_LENGTH = 20
    MOUTHPIECE_TENON_DIAMETER = 23.5

    def __init__(self):
        self.inner_radius = self.BORE_DIAMETER/2
        self.outer_radius = self.inner_radius + self.WALL_THICKNESS

        self.socket_radius = self.outer_radius + self.JOINT_CLEARANCE
        self.socket_outer_radius = self.outer_radius + self.JOINT_THICKNESS

        self.mouthpiece_socket_radius = self.MOUTHPIECE_TENON_DIAMETER/2 + self.MOUTHPIECE_CLEARANCE
        self.mouthpiece_socket_outer_radius = self.mouthpiece_socket_radius + self.WALL_THICKNESS

        split = self.BODY_SPLIT_AFTER_HOLE

        self.body_joint_z = self.z((self.TONE_HOLE_POSITIONS[split - 1] + self.TONE_HOLE_POSITIONS[split]) / 2)

    def z(self, position_from_top):
        return self.LENGTH - position_from_top

    def pipe(self, outer_radius, inner_radius, height):
        return cq.Workplane('XY').circle(outer_radius).circle(inner_radius).extrude(height)

    def hole(self, diameter, z):
        return cq.Workplane('YZ').circle(diameter/2).extrude(self.outer_radius).translate((0, 0, z))

    @cached_property
    def tube(self):
        tube = self.pipe(self.outer_radius, self.inner_radius, self.LENGTH)

        for position in self.TONE_HOLE_POSITIONS:
            tube = tube.cut(self.hole(self.TONE_HOLE_DIAMETER, self.z(position)))

        thumb_hole = self.hole(self.TONE_HOLE_DIAMETER, self.z(self.THUMB_HOLE_POSITION)).rotate((0, 0, 0), (0, 0, 1), 180)

        return tube.cut(thumb_hole)

    def segment(self, start, end=None):
        piece = self.tube

        if start > 0:
            piece = piece.faces('<Z').workplane(-start).split(keepBottom=True)

        if end is not None:
            piece = piece.faces('<Z').workplane(-(end - start)).split(keepTop=True)

        return piece

    def socket(self, z, bonded_below):
        sleeve = self.pipe(self.socket_outer_radius, self.socket_radius, self.JOINT_LENGTH)

        bond = self.pipe(self.socket_radius, self.outer_radius, self.JOINT_LENGTH/2).translate((0, 0, 0 if bonded_below else self.JOINT_LENGTH/2))

        return sleeve.union(bond).translate((0, 0, z - self.JOINT_LENGTH/2))

    def mouthpiece_socket(self):
        floor = self.pipe(self.mouthpiece_socket_outer_radius, self.inner_radius, self.WALL_THICKNESS)

        sleeve = (
            self.pipe(self.mouthpiece_socket_outer_radius, self.mouthpiece_socket_radius, self.MOUTHPIECE_TENON_LENGTH)
            .translate((0, 0, self.WALL_THICKNESS))
        )

        return floor.union(sleeve).translate((0, 0, self.LENGTH))

    def upper_body(self):
        return (
            self.segment(self.body_joint_z)
            .union(self.socket(self.body_joint_z, bonded_below=False))
            .union(self.mouthpiece_socket())
        )

    def lower_body(self):
        return self.segment(0, self.body_joint_z)

RED = 'hsl(10, 75%, 50%)'

OPACITY = 0.9

clarinet = BaroqueClarinet()

show_object(clarinet.upper_body(), RED, OPACITY)
show_object(clarinet.lower_body(), RED, OPACITY)
