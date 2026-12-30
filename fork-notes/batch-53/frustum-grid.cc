// SPDX-License-Identifier: Apache-2.0
// Write the nonlinear density grid used by vdb-filter-frustum-*.rdla. Link against OpenVDB.
#include <openvdb/io/File.h>
#include <openvdb/openvdb.h>

#include <exception>
#include <iostream>

int main(int argc, char** argv)
{
    if (argc != 2) {
        std::cerr << "usage: " << argv[0] << " frustum-density.vdb\n";
        return 2;
    }

    try {
        openvdb::initialize();
        auto grid = openvdb::FloatGrid::create(0.0f);
        grid->setName("density");
        grid->setGridClass(openvdb::GRID_FOG_VOLUME);
        auto transform = openvdb::math::Transform::createFrustumTransform(
            openvdb::BBoxd(openvdb::Vec3d(-12), openvdb::Vec3d(20)), .65, 5., .2);
        transform->postTranslate(openvdb::Vec3d(0, 0, -.5));
        grid->setTransform(transform);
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
        openvdb::io::File file(argv[1]);
        file.write(openvdb::GridPtrVec{grid});
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
