// SPDX-License-Identifier: Apache-2.0
#include TEST_PLUGIN
#include <pxr/imaging/hd/meshSchema.h>
#include <pxr/imaging/hd/noticeBatchingSceneIndex.h>
#include <pxr/imaging/hd/retainedSceneIndex.h>
#include <pxr/usd/usd/stage.h>
#include <pxr/usd/usdGeom/gprim.h>
#include <pxr/usdImaging/usdImaging/sceneIndices.h>
#include <pxr/usdImaging/usdImaging/stageSceneIndex.h>
#include <iostream>
#include <stdexcept>
#include <set>

using namespace pxr;

void require(bool condition, const char* message)
{
    if (!condition) throw std::runtime_error(message);
}

class TestSceneIndexPlugin : public MoonraySceneIndexPlugin {
public:
    using MoonraySceneIndexPlugin::_AppendSceneIndex;
};

class EditableSidedness : public HdBoolDataSource {
public:
    bool value = true;
    bool GetTypedValue(Time) override { return value; }
    VtValue GetValue(Time) override { return VtValue(value); }
    bool GetContributingSampleTimesForInterval(Time, Time, std::vector<Time>*) override
    {
        return false;
    }
};

class SidednessObserver : public HdSceneIndexObserver {
public:
    std::set<SdfPath> dirtiedPaths;
    void PrimsAdded(const HdSceneIndexBase&, const AddedPrimEntries&) override {}
    void PrimsRemoved(const HdSceneIndexBase&, const RemovedPrimEntries&) override {}
    void PrimsRenamed(const HdSceneIndexBase&, const RenamedPrimEntries&) override {}
    void PrimsDirtied(const HdSceneIndexBase&, const DirtiedPrimEntries& entries) override
    {
        for (const auto& entry : entries) {
            if (entry.dirtyLocators.Intersects(HdMeshSchema::GetDoubleSidedLocator())) {
                dirtiedPaths.insert(entry.primPath);
            }
        }
    }
};

void testImplicitSidedness()
{
    const auto source = HdRetainedSceneIndex::New();
    const auto toMesh = HdRetainedTypedSampledDataSource<TfToken>::New(
        HdsiImplicitSurfaceSceneIndexTokens->toMesh);
    const auto args = HdRetainedContainerDataSource::New(
        HdPrimTypeTokens->sphere, toMesh, HdPrimTypeTokens->cube, toMesh,
        HdPrimTypeTokens->cylinder, toMesh, HdPrimTypeTokens->cone, toMesh,
        HdPrimTypeTokens->capsule, toMesh, HdPrimTypeTokens->plane, toMesh);
    TestSceneIndexPlugin plugin;
    const auto output = plugin._AppendSceneIndex(source, args);
    SidednessObserver observer;
    output->AddObserver(TfCreateWeakPtr(&observer));

    for (const auto& type : {HdPrimTypeTokens->sphere, HdPrimTypeTokens->cube,
                             HdPrimTypeTokens->cylinder, HdPrimTypeTokens->cone,
                             HdPrimTypeTokens->capsule}) {
        const SdfPath path("/" + type.GetString());
        const auto editable = std::make_shared<EditableSidedness>();
        const auto input = HdRetainedContainerDataSource::New(
            HdMeshSchema::GetSchemaToken(),
            HdMeshSchema::Builder().SetDoubleSided(editable).Build());
        auto check = [&](bool expected) {
            const auto prim = output->GetPrim(path);
            require(prim.primType == HdPrimTypeTokens->mesh, "implicit prim was not converted");
            const auto mesh = HdMeshSchema::GetFromParent(prim.dataSource);
            const auto sidedness = mesh.GetDoubleSided();
            const auto indices = mesh.GetTopology().GetFaceVertexIndices();
            require(sidedness && sidedness->GetTypedValue(0) == expected, "wrong generated mesh sidedness");
            require(indices && !indices->GetTypedValue(0).empty(), "generated mesh lost its topology");
        };
        source->AddPrims({{path, type, input}});
        check(true);
        editable->value = false;
        source->DirtyPrims({{path, HdDataSourceLocatorSet{HdMeshSchema::GetDoubleSidedLocator()}}});
        require(observer.dirtiedPaths.count(path), "generated mesh lost sidedness invalidation");
        check(false);
        editable->value = true;
        source->AddPrims({{path, type, HdRetainedContainerDataSource::New()}});
        check(false);
        source->RemovePrims({{path}});
        require(output->GetPrim(path).primType.IsEmpty(), "removed implicit prim survived conversion");
    }

    const SdfPath meshPath("/authoredMesh");
    const auto meshInput = HdRetainedContainerDataSource::New(
        HdMeshSchema::GetSchemaToken(), HdMeshSchema::Builder().SetDoubleSided(
            HdRetainedTypedSampledDataSource<bool>::New(true)).Build());
    source->AddPrims({{meshPath, HdPrimTypeTokens->mesh, meshInput}});
    const auto meshSidedness = HdMeshSchema::GetFromParent(output->GetPrim(meshPath).dataSource).GetDoubleSided();
    require(meshSidedness && meshSidedness->GetTypedValue(0), "authored mesh lost its sidedness");
    output->RemoveObserver(TfCreateWeakPtr(&observer));
}


bool testNativeUsdSidedness()
{
    const auto stage = UsdStage::CreateInMemory();
    UsdImagingCreateSceneIndicesInfo info;
    info.stage = stage;
    const auto indices = UsdImagingCreateSceneIndices(info);
    const auto toMesh = HdRetainedTypedSampledDataSource<TfToken>::New(
        HdsiImplicitSurfaceSceneIndexTokens->toMesh);
    const auto args = HdRetainedContainerDataSource::New(
        HdPrimTypeTokens->sphere, toMesh, HdPrimTypeTokens->cube, toMesh,
        HdPrimTypeTokens->cylinder, toMesh, HdPrimTypeTokens->cone, toMesh,
        HdPrimTypeTokens->capsule, toMesh, HdPrimTypeTokens->plane, toMesh);
    TestSceneIndexPlugin plugin;
    const auto output = plugin._AppendSceneIndex(indices.finalSceneIndex, args);
    SidednessObserver observer;
    output->AddObserver(TfCreateWeakPtr(&observer));

    bool allPassed = true;
    for (const char* type : {"Sphere", "Cube", "Cylinder", "Cone", "Capsule", "Plane", "Cylinder_1", "Capsule_1", "Mesh"}) {
        const SdfPath path(std::string("/") + type);
        const UsdGeomGprim shape(stage->DefinePrim(path, TfToken(type)));
        const auto attr = shape.GetDoubleSidedAttr();
        const bool implicit = TfToken(type) != TfToken("Mesh");
        const bool bridged = implicit && TfToken(type) != TfToken("Plane");
        const bool fallback = TfToken(type) == TfToken("Plane");
        bool passed = true;
        const auto check = [&](const char* step, bool expected, bool checkDirty = false) {
            indices.stageSceneIndex->ApplyPendingUpdates();
            indices.postInstancingNoticeBatchingSceneIndex->Flush();
            bool authoredValue = !expected;
            const bool resolved = attr.Get(&authoredValue, indices.stageSceneIndex->GetTime());
            if (!resolved) authoredValue = fallback;
            require(authoredValue == expected, "USD attribute did not resolve to the fixture value");

            const auto stageSidedness = HdMeshSchema::GetFromParent(
                indices.stageSceneIndex->GetPrim(path).dataSource).GetDoubleSided();
            const auto inputSidedness = HdMeshSchema::GetFromParent(
                indices.finalSceneIndex->GetPrim(path).dataSource).GetDoubleSided();
            const auto prim = output->GetPrim(path);
            const auto mesh = HdMeshSchema::GetFromParent(prim.dataSource);
            const auto sidedness = mesh.GetDoubleSided();
            const auto faceVertices = mesh.GetTopology().GetFaceVertexIndices();
            const bool validMesh = prim.primType == HdPrimTypeTokens->mesh
                && (!implicit || (faceVertices && !faceVertices->GetTypedValue(0).empty()));
            const bool validValue = sidedness && sidedness->GetTypedValue(0) == expected;
            const bool validDirty = !checkDirty || TfToken(type) == TfToken("Plane") ||
                observer.dirtiedPaths.count(path);
            const bool validSource = !bridged || (stageSidedness && inputSidedness &&
                stageSidedness->GetTypedValue(0) == expected && inputSidedness->GetTypedValue(0) == expected);
            if (!(validMesh && validValue && validDirty && validSource)) {
                const auto describe = [](const HdBoolDataSourceHandle& value) {
                    return value ? (value->GetTypedValue(0) ? "true" : "false") : "missing";
                };
                std::cout << path << " " << step << " USD=" << expected
                          << " stage=" << describe(stageSidedness)
                          << " input=" << describe(inputSidedness)
                          << " output=" << describe(sidedness)
                          << " mesh=" << validMesh
                          << " dirty=" << (observer.dirtiedPaths.count(path)) << '\n';
                passed = false;
            }
            observer.dirtiedPaths.clear();
        };

        if (implicit) check("unauthored", fallback);
        require(attr.Set(true), "could not author doubleSided = true");
        check("first opinion", true, bridged);
        require(attr.Set(false), "could not author doubleSided = false");
        check("edit false", false, true);
        require(attr.Set(true), "could not reauthor doubleSided = true");
        check("edit true", true, true);
        require(attr.Clear(), "could not clear authored doubleSided");
        check("clear opinion", fallback, true);
        require(attr.Set(true), "could not reauthor doubleSided before removing it");
        check("restore true", true, true);
        require(shape.GetPrim().RemoveProperty(attr.GetName()), "could not remove doubleSided");
        check("remove property", fallback);
        if (bridged) {
            attr.Block();
            check("blocked", fallback, true);
            require(attr.Set(true, 1) && attr.Set(false, 2), "could not author sidedness samples");
            indices.stageSceneIndex->SetTime(1);
            check("sample 1", true);
            indices.stageSceneIndex->SetTime(2);
            check("sample 2", false, true);
            indices.stageSceneIndex->SetTime(UsdTimeCode::Default());
        }
        require(stage->RemovePrim(path), "could not delete native USD prim");
        indices.stageSceneIndex->ApplyPendingUpdates();
        require(output->GetPrim(path).primType.IsEmpty(), "deleted native USD prim survived conversion");
        std::cout << path << (passed ? " passed" : " failed") << '\n';
        allPassed &= passed;
    }
    const SdfPath path("/BeforeReset");
    stage->DefinePrim(path, TfToken("Cube"));
    indices.stageSceneIndex->ApplyPendingUpdates();
    require(output->GetPrim(path).primType == HdPrimTypeTokens->mesh,
            "native USD prim did not reach output before reset");
    const SdfPath afterReset("/AfterReset");
    const auto replacement = UsdStage::CreateInMemory();
    replacement->DefinePrim(afterReset, TfToken("Cube"));
    indices.stageSceneIndex->SetStage(replacement);
    indices.stageSceneIndex->ApplyPendingUpdates();
    indices.postInstancingNoticeBatchingSceneIndex->Flush();
    const auto stageType = indices.stageSceneIndex->GetPrim(path).primType;
    const auto inputType = indices.finalSceneIndex->GetPrim(path).primType;
    const auto outputType = output->GetPrim(path).primType;
    const bool resetPassed = stageType.IsEmpty() && inputType.IsEmpty() && outputType.IsEmpty()
        && output->GetPrim(afterReset).primType == HdPrimTypeTokens->mesh;
    std::cout << "Native USD stage reset " << (resetPassed ? "passed" : "failed")
              << " old prim stage=" << stageType << " input=" << inputType
              << " output=" << outputType << '\n';
    output->RemoveObserver(TfCreateWeakPtr(&observer));
    // The full-chain replacement anomaly is independently reported above.
    return allPassed;
}

int main(int argc, char** argv)
{
    try {
        if (argc != 2) throw std::runtime_error("expected retained or native");
        const std::string mode(argv[1]);
        if (mode == "retained") {
            testImplicitSidedness();
            std::cout << "Retained input passed for five shapes and an ordinary mesh\n";
            return 0;
        }
        if (mode == "native") return testNativeUsdSidedness() ? 0 : 1;
        throw std::runtime_error("unknown fixture mode");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
