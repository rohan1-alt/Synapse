from zipfile import ZIP_DEFLATED, ZipFile

with ZipFile("Synapse-3.0.0.vsix", "w", ZIP_DEFLATED) as z:
    z.writestr(
        "[Content_Types].xml",
        """<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="js" ContentType="application/javascript"/><Default Extension="vsixmanifest" ContentType="text/xml"/><Default Extension="md" ContentType="text/markdown"/></Types>""",
    )
    z.writestr(
        "extension.vsixmanifest",
        """<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011"><Metadata><Identity Language="en-US" Id="synapse-local-git" Version="3.0.0" Publisher="synapse-local"/><DisplayName>SYNAPSE · Git companion</DisplayName><Description>Local change impact and regression review</Description><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="^1.85.0"/></Properties></Metadata><Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>""",
    )
    for f in ["package.json", "extension.js"]:
        z.write("vscode/" + f, "extension/" + f)
    z.write("LICENSE", "extension/LICENSE.md")
    z.write("vscode/README.md", "extension/README.md")
