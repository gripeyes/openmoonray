// SPDX-License-Identifier: Apache-2.0
// Write the density grid used by volumes.py. Link against OpenVDB.
#include <openvdb/io/File.h>
#include <openvdb/openvdb.h>

#include <exception>
#include <iostream>

int main(int argc, char** argv)
{
    if (argc != 2) {
        std::cerr << "usage: " << argv[0] << " density.vdb\n";
        return 2;
    }

    try {
        openvdb::initialize();
        auto grid = openvdb::FloatGrid::create(0.0f);
        grid->setName("density");
        grid->setGridClass(openvdb::GRID_FOG_VOLUME);
        grid->setTransform(openvdb::math::Transform::createLinearTransform(0.2));
        auto accessor = grid->getAccessor();
        // Nonuniform in all axes. Zero background and sharp active boundaries
        // exercise interpolation and random offsets near the edge of the card.
        for (int z = -2; z <= 2; ++z) {
            for (int y = -6; y <= 6; ++y) {
                for (int x = -8; x <= 8; ++x) {
                    const float density = 0.12f + (x + 8) * 0.036f
                        + (y >= 0 ? 0.12f : 0.0f) + (z + 2) * 0.028f;
                    accessor.setValue(openvdb::Coord(x, y, z), density);
                }
            }
        }
        // Preserve nonzero inactive values, active and inactive constant tiles
        // and a distinct red channel in a transformed vector field.
        auto vector = openvdb::VectorGrid::create(openvdb::Vec3f(.04f, .8f, 0.f));
        vector->setName("color");
        auto transform = openvdb::math::Transform::createLinearTransform(.145);
        transform->postTranslate(openvdb::Vec3d(.02, -.03, -.25));
        vector->setTransform(transform);
        vector->tree().addTile(1, openvdb::Coord(-8, 0, 0), openvdb::Vec3f(.72f, .1f, 1.f), true);
        vector->tree().addTile(1, openvdb::Coord(0, -8, 0), openvdb::Vec3f(.44f, .3f, .2f), false);
        vector->tree().setValueOff(openvdb::Coord(-1, -3, 2), openvdb::Vec3f(.95f));
        openvdb::io::File file(argv[1]);
        file.write(openvdb::GridPtrVec{grid, vector});
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
