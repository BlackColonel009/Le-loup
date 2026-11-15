using System;
using UnityEditor;

public sealed class NewBoostArtifactImporter : AssetPostprocessor
{
    const string Folder="Assets/Refonte/Boost/";
    void OnPreprocessModel()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var importer=(ModelImporter)assetImporter;
        importer.animationType=ModelImporterAnimationType.None;importer.importAnimation=false;
        importer.meshCompression=ModelImporterMeshCompression.Off;
        importer.optimizeMeshVertices=false;importer.optimizeMeshPolygons=false;
        importer.weldVertices=false;importer.materialImportMode=ModelImporterMaterialImportMode.None;
        importer.importCameras=false;importer.importLights=false;
    }
    void OnPreprocessTexture()
    {
        if(!assetPath.StartsWith(Folder,StringComparison.Ordinal))return;
        var importer=(TextureImporter)assetImporter;
        importer.textureType=assetPath.EndsWith("_1.png",StringComparison.Ordinal)
            ? TextureImporterType.NormalMap:TextureImporterType.Default;
        importer.textureCompression=TextureImporterCompression.Uncompressed;
        importer.crunchedCompression=false;importer.npotScale=TextureImporterNPOTScale.None;
        importer.maxTextureSize=8192;importer.mipmapEnabled=false;
    }
}
