// Prints the words that the text recognition of macOS finds in a picture, as JSON: swift read.swift PICTURE
import Foundation
import Vision

let request = VNRecognizeTextRequest()
request.recognitionLevel = .accurate
request.usesLanguageCorrection = false
try VNImageRequestHandler(url: URL(fileURLWithPath: CommandLine.arguments[1])).perform([request])
let found = (request.results ?? []).compactMap { line -> [String: Any]? in
    guard let best = line.topCandidates(1).first else { return nil }
    let box = line.boundingBox
    return ["words": best.string, "left": (box.minX * 1000).rounded() / 1000, "right": (box.maxX * 1000).rounded() / 1000, "bottom": (box.minY * 1000).rounded() / 1000]
}
print(String(data: try JSONSerialization.data(withJSONObject: found, options: [.sortedKeys]), encoding: .utf8)!)
