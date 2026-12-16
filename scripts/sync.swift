import Foundation

struct Extraction: Decodable {
  struct Label: Decodable {
    let key: String
    let comment: String
  }

  let tables: [String: [Label]]
}

struct Reference: Encodable {
  struct Label: Encodable {
    var comments: [String] = []
  }

  struct MenuItem: Encodable {
    let comments: [String]
    var ids: [String] = []
  }

  let labels: [String: Label]
  let menu: [String: MenuItem]
}

struct SyncError: Error, CustomStringConvertible {
  let description: String
  init(_ text: String) { description = text }
}

func extractLabels(_ files: [URL]) throws -> [String: Reference.Label] {
  let directory = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString)
  try FileManager.default.createDirectory(at: directory, withIntermediateDirectories: false)
  defer {
    do { try FileManager.default.removeItem(at: directory) }
    catch { FileHandle.standardError.write(Data("Cannot remove \(directory.path): \(error)\n".utf8)) }
  }

  let tool = Process()
  tool.executableURL = URL(fileURLWithPath: "/usr/bin/xcrun")
  tool.arguments = ["xcstringstool", "extract", "--modern-localizable-strings", "-o", directory.path] + files.map(\.path)

  try tool.run()
  tool.waitUntilExit()

  guard tool.terminationStatus == 0 else {
    throw SyncError("String extraction failed")
  }

  var labels: [String: Reference.Label] = [:]
  for file in files {
    let name = file.deletingPathExtension().lastPathComponent
    let data = try Data(contentsOf: directory.appendingPathComponent("\(name)-swift.stringsdata"))
    let extraction = try JSONDecoder().decode(Extraction.self, from: data)
    guard let rows = extraction.tables["Localizable"], !rows.isEmpty else {
      throw SyncError("No labels extracted from \(file.path)")
    }

    for row in rows {
      labels[row.key, default: .init()].comments.append(row.comment)
    }
  }

  return labels
}

func extractMenu(_ catalog: URL, storyboard: URL, notes: [String: String]) throws -> [String: Reference.MenuItem] {
  let data = try Data(contentsOf: catalog)
  guard let source = try JSONSerialization.jsonObject(with: data) as? [String: Any],
        source["sourceLanguage"] as? String == "en",
        let strings = source["strings"] as? [String: [String: Any]] else {
    throw SyncError("Expected an English menu catalog")
  }

  let document = try XMLDocument(contentsOf: storyboard)
  let updateID = try document.nodes(forXPath: "//outlet[@property='mainUpdateItem']/@destination").first?.stringValue
  var menu: [String: Reference.MenuItem] = [:]
  var owners: [String: String] = [:]
  for (key, entry) in strings.sorted(by: { $0.key < $1.key }) {
    guard entry["shouldTranslate"] as? Bool != false,
          entry["extractionState"] as? String == "extracted_with_value" else {
      continue
    }

    let id = String(key.prefix(while: { $0 != "." }))
    guard key == "\(id).title",
          let locales = entry["localizations"] as? [String: [String: [String: String]]],
          let title = locales["en"]?["stringUnit"]?["value"],
          let node = try document.nodes(forXPath: "//*[@id='\(id)']").first as? XMLElement,
          node.attribute(forName: "title")?.stringValue == title else {
      throw SyncError("Cannot match \(key) to its storyboard title")
    }

    // A submenu and its owning item often have the same title, but distinct IDs.
    let owner = node.name == "menu" && node.parent?.name == "menuItem" ? node.parent as? XMLElement : node
    guard let owner, let ownerID = owner.attribute(forName: "id")?.stringValue else {
      throw SyncError("Missing menu owner for \(key)")
    }

    var parts = [title]
    var parent = owner.parent
    while let element = parent as? XMLElement {
      if element.name == "menuItem" {
        if let name = element.attribute(forName: "title")?.stringValue {
          parts.append(name)
        } else if element.attribute(forName: "id")?.stringValue == updateID {
          parts.append("[Update]")
        } else {
          throw SyncError("Unnamed menu above \(key)")
        }
      }

      parent = element.parent
    }

    let path = parts.reversed().joined(separator: " > ")
    if let previous = owners[path], previous != ownerID {
      throw SyncError("Ambiguous menu path: \(path)")
    }

    owners[path] = ownerID
    let comments = notes[path].map { [$0] } ?? []
    menu[path, default: .init(comments: comments)].ids.append(key)
  }

  guard !menu.isEmpty else {
    throw SyncError("No eligible menu titles")
  }

  return menu
}

func syncReference() throws {
  guard CommandLine.arguments.count == 2 else {
    throw SyncError("Usage: swift scripts/sync.swift ../MarkEdit")
  }

  // Use MarkEdit's export inputs without running any of its build scripts.
  let root = URL(fileURLWithPath: CommandLine.arguments[1], isDirectory: true).standardizedFileURL
  let data = try Data(contentsOf: root.appendingPathComponent("MarkEdit.xcodeproj/project.xcproj"))
  guard let project = try JSONSerialization.jsonObject(with: data, options: .json5Allowed) as? [String: Any],
        let targets = project["targets"] as? [[String: Any]],
        let phases = targets.first(where: { $0["name"] as? String == "MarkEditMac" })?["build-phases"] as? [Any],
        let phase = phases.compactMap({ $0 as? [String: Any] }).first(where: { $0["name"] as? String == "Export Language Pack Keys" }),
        let inputs = phase["input-paths"] as? [String] else {
    throw SyncError("Missing MarkEdit language pack export phase")
  }

  let files = try inputs.map { path in
    guard path.hasPrefix("$(SRCROOT)/") else {
      throw SyncError("Unexpected source path: \(path)")
    }

    return root.appendingPathComponent(String(path.dropFirst("$(SRCROOT)/".count)))
  }

  guard let catalog = files.first, catalog.lastPathComponent == "Main.xcstrings",
        files.count > 1, files.dropFirst().allSatisfy({ $0.pathExtension == "swift" }) else {
    throw SyncError("Unexpected language pack export inputs")
  }

  let notesURL = URL(fileURLWithPath: #filePath).deletingLastPathComponent()
    .deletingLastPathComponent().appendingPathComponent("menu-notes.json")
  let notes = try JSONDecoder().decode([String: String].self, from: Data(contentsOf: notesURL))
  let reference = try Reference(
    labels: extractLabels(Array(files.dropFirst())),
    menu: extractMenu(
      catalog,
      storyboard: root.appendingPathComponent("MarkEditMac/Base.lproj/Main.storyboard"),
      notes: notes
    )
  )

  let encoder = JSONEncoder()
  encoder.outputFormatting = [.prettyPrinted, .sortedKeys, .withoutEscapingSlashes]

  // Foundation's pretty printer spreads empty comment lists over three lines.
  let json = String(decoding: try encoder.encode(reference), as: UTF8.self)
  let output = json.replacing(#/\[\n\s*\]/#, with: "[]") + "\n"
  try output.write(toFile: "reference.json", atomically: true, encoding: .utf8)
  print("\(reference.labels.count) labels, \(reference.menu.count) menu paths")
}

do {
  try syncReference()
} catch {
  FileHandle.standardError.write(Data("Sync failed: \(error)\n".utf8))
  exit(1)
}
