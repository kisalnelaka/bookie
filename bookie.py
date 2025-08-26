from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from jnius import autoclass
from kivy.clock import Clock
import os
import time
import re
from android.permissions import request_permissions, Permission

# Android-specific imports for NFC, permissions, and sharing
try:
    NfcAdapter = autoclass('android.nfc.NfcAdapter')
    NdefRecord = autoclass('android.nfc.NdefRecord')
    NdefMessage = autoclass('android.nfc.NdefMessage')
    Intent = autoclass('android.content.Intent')
    Activity = autoclass('org.kivy.android.PythonActivity')
    Environment = autoclass('android.os.Environment')
    Context = autoclass('android.content.Context')
    IntentFilter = autoclass('android.content.IntentFilter')
    PendingIntent = autoclass('android.app.PendingIntent')
    Uri = autoclass('android.net.Uri')
    Tag = autoclass('android.nfc.Tag')
    NfcA = autoclass('android.nfc.tech.NfcA')
    NfcB = autoclass('android.nfc.tech.NfcB')
    IsoDep = autoclass('android.nfc.tech.IsoDep')
    MifareClassic = autoclass('android.nfc.tech.MifareClassic')
except ImportError:
    print("NFC not supported on this platform")

class NFCReaderApp(App):
    def __init__(self):
        super().__init__()
        self.nfc_adapter = None
        self.activity = None
        self.tag_history = []
        self.history_label = None
        self.file_prefix_input = None
        self.scanning = False
        try:
            self.activity = Activity.mActivity
            self.nfc_adapter = NfcAdapter.getDefaultAdapter(self.activity)
        except:
            self.nfc_adapter = None

    def build(self):
        # Request permissions dynamically
        request_permissions([Permission.NFC, Permission.WRITE_EXTERNAL_STORAGE, Permission.READ_EXTERNAL_STORAGE])
        
        # Main layout
        layout = BoxLayout(orientation='vertical', padding=10, spacing=10)
        
        # Status label
        self.status_label = Label(text="Tap an NFC tag to read data", size_hint=(1, 0.2))
        layout.add_widget(self.status_label)
        
        # File prefix input
        self.file_prefix_input = TextInput(text="nfc_data", hint_text="Enter file prefix", size_hint=(1, 0.1))
        layout.add_widget(self.file_prefix_input)
        
        # Buttons
        button_layout = BoxLayout(size_hint=(1, 0.1), spacing=10)
        scan_button = Button(text="Toggle NFC Scan", size_hint=(0.5, 1))
        scan_button.bind(on_press=self.toggle_nfc_scan)
        share_button = Button(text="Share Last Data", size_hint=(0.5, 1))
        share_button.bind(on_press=self.share_data)
        button_layout.add_widget(scan_button)
        button_layout.add_widget(share_button)
        layout.add_widget(button_layout)
        
        # Tag history display
        scroll = ScrollView(size_hint=(1, 0.6))
        self.history_grid = GridLayout(cols=1, size_hint_y=None, height=0, spacing=5)
        self.history_grid.bind(minimum_height=self.history_grid.setter('height'))
        scroll.add_widget(self.history_grid)
        layout.add_widget(scroll)
        
        return layout

    def toggle_nfc_scan(self, instance):
        if self.nfc_adapter is None:
            self.status_label.text = "NFC not supported on this device"
            return
        if not self.nfc_adapter.isEnabled():
            self.status_label.text = "Please enable NFC in settings"
            return
        if instance.text == "Toggle NFC Scan":
            self.enable_foreground_dispatch()
            instance.text = "Stop NFC Scan"
            self.scanning = True
            self.status_label.text = "Ready to scan NFC tag..."
        else:
            self.disable_foreground_dispatch()
            instance.text = "Toggle NFC Scan"
            self.scanning = False
            self.status_label.text = "NFC scanning stopped"

    def enable_foreground_dispatch(self):
        try:
            intent = Intent(self.activity, self.activity.getClass())
            intent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP)
            pending_intent = PendingIntent.getActivity(self.activity, 0, intent, 0)
            intent_filters = [
                IntentFilter(NfcAdapter.ACTION_NDEF_DISCOVERED),
                IntentFilter(NfcAdapter.ACTION_TECH_DISCOVERED),
                IntentFilter(NfcAdapter.ACTION_TAG_DISCOVERED)
            ]
            for filt in intent_filters:
                filt.addDataType("*/*")
            tech_list = [
                ['android.nfc.tech.NfcA'],
                ['android.nfc.tech.NfcB'],
                ['android.nfc.tech.IsoDep'],
                ['android.nfc.tech.MifareClassic']
            ]
            self.nfc_adapter.enableForegroundDispatch(self.activity, pending_intent, intent_filters, tech_list)
        except Exception as e:
            self.status_label.text = f"Error enabling NFC dispatch: {str(e)}"

    def disable_foreground_dispatch(self):
        try:
            self.nfc_adapter.disableForegroundDispatch(self.activity)
        except Exception as e:
            self.status_label.text = f"Error disabling NFC dispatch: {str(e)}"

    def process_nfc_intent(self, intent):
        action = intent.getAction()
        tag = intent.getParcelableExtra(NfcAdapter.EXTRA_TAG)
        data = ""
        tag_type = "Unknown"

        try:
            if action == NfcAdapter.ACTION_NDEF_DISCOVERED:
                parcelables = intent.getParcelableArrayExtra(NfcAdapter.EXTRA_NDEF_MESSAGES)
                if parcelables:
                    for message in parcelables:
                        ndef_message = NdefMessage.cast(message)
                        records = ndef_message.getRecords()
                        for record in records:
                            payload = record.getPayload()
                            try:
                                data = payload.decode('utf-8')
                                data = re.sub(r'[^\x20-\x7E]', '', data)  # Sanitize
                                tag_type = "NDEF"
                            except:
                                data = payload.hex()
                                tag_type = "NDEF (Raw)"
            elif action in [NfcAdapter.ACTION_TECH_DISCOVERED, NfcAdapter.ACTION_TAG_DISCOVERED]:
                tech_list = tag.getTechList()
                if 'android.nfc.tech.NfcA' in tech_list:
                    nfc_a = NfcA.get(tag)
                    nfc_a.connect()
                    data = nfc_a.getTag().getId().hex()  # Read tag ID
                    tag_type = "NFC-A"
                    nfc_a.close()
                elif 'android.nfc.tech.NfcB' in tech_list:
                    nfc_b = NfcB.get(tag)
                    nfc_b.connect()
                    data = nfc_b.getTag().getId().hex()
                    tag_type = "NFC-B"
                    nfc_b.close()
                elif 'android.nfc.tech.MifareClassic' in tech_list:
                    mifare = MifareClassic.get(tag)
                    mifare.connect()
                    try:
                        # Attempt default key authentication
                        key = bytes([0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF])
                        mifare.authenticateSectorWithKeyA(0, key)
                        data = mifare.readBlock(0).hex()
                        tag_type = "MIFARE Classic"
                    except:
                        data = mifare.getTag().getId().hex()
                        tag_type = "MIFARE Classic (ID only)"
                    mifare.close()
                elif 'android.nfc.tech.IsoDep' in tech_list:
                    iso_dep = IsoDep.get(tag)
                    iso_dep.connect()
                    # Example APDU for selecting Visa AID
                    visa_aid = bytes([0x00, 0xA4, 0x04, 0x00, 0x07, 0xA0, 0x00, 0x00, 0x00, 0x04, 0x10, 0x10])
                    try:
                        response = iso_dep.transceive(visa_aid)
                        data = response.hex()
                        tag_type = "EMV (Visa AID)"
                    except:
                        data = iso_dep.getTag().getId().hex()
                        tag_type = "EMV (ID only)"
                    iso_dep.close()

            if data:
                self.tag_history.append(f"{tag_type}: {data}")
                self.update_history_display()
                self.status_label.text = f"{tag_type} Data: {data[:50]}..."
                self.save_to_file(data, tag_type)
            else:
                self.status_label.text = "No readable data from tag"
        except Exception as e:
            self.status_label.text = f"Error reading tag: {str(e)}"

    def update_history_display(self):
        self.history_grid.clear_widgets()
        for i, data in enumerate(self.tag_history[-10:], 1):  # Show last 10 tags
            label = Label(text=f"Tag {i}: {data[:50]}...", size_hint_y=None, height=30)
            self.history_grid.add_widget(label)

    def save_to_file(self, data, tag_type):
        try:
            storage_dir = Environment.getExternalStoragePublicDirectory(
                Environment.DIRECTORY_DOCUMENTS).getAbsolutePath()
            prefix = re.sub(r'[^\w]', '', self.file_prefix_input.text) or "nfc_data"
            filename = f"{prefix}_{tag_type.replace(' ', '_')}_{int(time.time())}.txt"
            filepath = os.path.join(storage_dir, filename)
            with open(filepath, 'w') as f:
                f.write(f"Tag Type: {tag_type}\nData: {data}")
            self.status_label.text += f"\nSaved to {filename}"
            self.last_file = filepath
        except Exception as e:
            self.status_label.text += f"\nError saving file: {str(e)}"

    def share_data(self, instance):
        try:
            if hasattr(self, 'last_file'):
                intent = Intent(Intent.ACTION_SEND)
                intent.setType("text/plain")
                intent.putExtra(Intent.EXTRA_STREAM, Uri.parse(f"file://{self.last_file}"))
                intent.putExtra(Intent.EXTRA_SUBJECT, "NFC Data")
                intent.putExtra(Intent.EXTRA_TEXT, "Sharing NFC data file")
                self.activity.startActivity(Intent.createChooser(intent, "Share NFC Data"))
            else:
                self.status_label.text = "No data to share yet"
        except Exception as e:
            self.status_label.text = f"Error sharing data: {str(e)}"

    def on_resume(self):
        if self.activity and self.scanning:
            intent = self.activity.getIntent()
            if intent.getAction() in [NfcAdapter.ACTION_NDEF_DISCOVERED, NfcAdapter.ACTION_TECH_DISCOVERED, NfcAdapter.ACTION_TAG_DISCOVERED]:
                self.process_nfc_intent(intent)

    def on_new_intent(self, intent):
        if intent.getAction() in [NfcAdapter.ACTION_NDEF_DISCOVERED, NfcAdapter.ACTION_TECH_DISCOVERED, NfcAdapter.ACTION_TAG_DISCOVERED]:
            self.process_nfc_intent(intent)

if __name__ == '__main__':
    NFCReaderApp().run()