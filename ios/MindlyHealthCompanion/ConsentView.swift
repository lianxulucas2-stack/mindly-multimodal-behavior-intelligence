import SwiftUI

/// Per-modality, consent-first UI. Nothing is read from HealthKit until the
/// guardian explicitly toggles a data type on and grants authorization.
struct ConsentView: View {
    @Binding var consent: ConsentState
    @ObservedObject var healthKit: HealthKitManager
    var onContinue: () -> Void

    var body: some View {
        NavigationView {
            Form {
                Section {
                    Text("You control exactly what is shared. Each data type is off by default. "
                         + "This app never diagnoses anything and shares data only with the caregiver "
                         + "or provider you designate.")
                        .font(.footnote)
                        .foregroundColor(.secondary)
                }

                Section(header: Text("Lifestyle context data")) {
                    Toggle("Sleep analysis", isOn: $consent.sleep)
                    Toggle("Activity (steps, exercise, energy)", isOn: $consent.activity)
                    Toggle("Heart rate", isOn: $consent.heartRate)
                    Toggle("Heart-rate variability (HRV)", isOn: $consent.hrv)
                    Toggle("Routine consistency", isOn: $consent.routine)
                }

                if let err = healthKit.lastError {
                    Section { Text(err).font(.footnote).foregroundColor(.red) }
                }

                Section {
                    Button {
                        healthKit.requestAuthorization(consent: consent) { _ in onContinue() }
                    } label: {
                        Text(consent.anyGranted ? "Grant access & continue" : "Continue without data")
                            .frame(maxWidth: .infinity)
                    }
                    .disabled(false)
                }

                Section(footer: Text("Data minimization: only the toggles you enable are ever requested "
                                     + "from HealthKit. You can revoke access at any time in Settings.")) {
                    EmptyView()
                }
            }
            .navigationTitle("Consent")
        }
    }
}
