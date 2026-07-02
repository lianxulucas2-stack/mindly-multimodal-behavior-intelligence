import SwiftUI

/// Preview and export the daily HealthKit payload. The exported JSON matches
/// the backend's expected schema and can be POSTed to
/// `POST /api/upload/healthkit`.
struct HealthDataExportView: View {
    let studentId: String
    @Binding var consent: ConsentState
    @ObservedObject var healthKit: HealthKitManager

    @State private var payload: HealthDailyExport?
    @State private var jsonText: String = ""
    @State private var isUploading = false
    @State private var uploadResult: String?

    /// Base URL of the FastAPI backend (adjust for your environment).
    private let backendBase = "http://localhost:8000"

    var body: some View {
        NavigationView {
            ScrollView {
                VStack(alignment: .leading, spacing: 16) {
                    Text("Daily export for \(studentId)")
                        .font(.headline)

                    Button("Build today's export") { build() }
                        .buttonStyle(.borderedProminent)

                    if !jsonText.isEmpty {
                        Text(jsonText)
                            .font(.system(.footnote, design: .monospaced))
                            .padding(12)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .background(Color(.secondarySystemBackground))
                            .cornerRadius(10)

                        Button {
                            upload()
                        } label: {
                            HStack {
                                if isUploading { ProgressView() }
                                Text("Upload to platform")
                            }
                            .frame(maxWidth: .infinity)
                        }
                        .buttonStyle(.bordered)
                        .disabled(isUploading)
                    }

                    if let result = uploadResult {
                        Text(result).font(.footnote).foregroundColor(.secondary)
                    }

                    Text("This is lifestyle context only. It contextualizes behavioral variation and is "
                         + "not a diagnostic measure.")
                        .font(.caption)
                        .foregroundColor(.secondary)
                }
                .padding()
            }
            .navigationTitle("Export")
        }
    }

    private func build() {
        healthKit.buildDailyExport(studentId: studentId, date: Date(), consent: consent) { export in
            self.payload = export
            guard let export else { return }
            let encoder = JSONEncoder()
            encoder.outputFormatting = [.prettyPrinted, .sortedKeys]
            if let data = try? encoder.encode(export), let str = String(data: data, encoding: .utf8) {
                self.jsonText = str
            }
        }
    }

    private func upload() {
        guard let payload,
              let url = URL(string: "\(backendBase)/api/upload/healthkit") else { return }
        isUploading = true
        uploadResult = nil
        var req = URLRequest(url: url)
        req.httpMethod = "POST"
        req.setValue("application/json", forHTTPHeaderField: "Content-Type")
        req.httpBody = try? JSONEncoder().encode(payload)

        URLSession.shared.dataTask(with: req) { data, resp, err in
            DispatchQueue.main.async {
                isUploading = false
                if let err { uploadResult = "Upload failed: \(err.localizedDescription)"; return }
                let code = (resp as? HTTPURLResponse)?.statusCode ?? 0
                uploadResult = code == 200 ? "Uploaded successfully." : "Server returned HTTP \(code)."
            }
        }.resume()
    }
}
