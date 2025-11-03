# Getting Your Audible Activation Bytes

This guide explains how to obtain your Audible activation bytes for converting .aax audiobook files to MP3.

## ⚖️ Legal Notice

**Activation bytes are YOUR credentials** for YOUR purchased audiobooks. This is legal personal use for format-shifting content you own. This is NOT piracy.

- ✅ You must own the audiobooks you convert
- ✅ This is for personal archival/backup only
- ❌ Do NOT share your activation bytes
- ❌ Do NOT distribute converted files

---

## What Are Activation Bytes?

Activation bytes are an 8-character hexadecimal code (e.g., `1A2B3C4D`) that unlocks YOUR Audible audiobooks. Think of them as a key derived from your Audible account credentials.

- **Format**: 8 hex characters (0-9, A-F)
- **Example**: `1A2B3C4D`, `DEADBEEF`, `CAFEBABE`
- **Unique**: Tied to YOUR Audible account
- **Persistent**: Same for all your audiobooks

---

## Method 1: audible-activator (Easiest)

### Installation

```bash
# Using pip
pip install audible-activator

# Or from source
git clone https://github.com/inAudible-NG/audible-activator
cd audible-activator
pip install .
```

### Usage

```bash
audible-activator
```

**Follow the prompts**:
1. Enter your Audible email
2. Enter your Audible password
3. Complete any 2FA if enabled
4. The tool will display your activation bytes

**Save the 8-character code** - you only need to do this once!

### Example Output

```
Your activation bytes: 1A2B3C4D

Save this code! You'll need it to convert your audiobooks.
```

### Repository

- **GitHub**: [inAudible-NG/audible-activator](https://github.com/inAudible-NG/audible-activator)
- **License**: BSD 3-Clause
- **Status**: Maintained

---

## Method 2: audible-cli (Advanced)

### Installation

```bash
pip install audible-cli
```

### Setup

```bash
# First time setup
audible quickstart
```

Follow prompts to:
1. Sign in to your Audible account
2. Choose your country/region
3. Authorize the application

### Get Activation Bytes

```bash
audible activation-bytes
```

Output:
```
Your activation bytes: 1A2B3C4D
```

### Additional Features

audible-cli can also:
- Download your audiobook library metadata
- Manage your Audible library
- Download cover art and chapters

```bash
# List your library
audible library list

# Get book details
audible library list --title "Book Title"
```

### Repository

- **GitHub**: [mkb79/audible-cli](https://github.com/mkb79/audible-cli)
- **PyPI**: [audible-cli](https://pypi.org/project/audible-cli/)
- **Status**: Actively maintained

---

## Method 3: Rainbow Tables (Offline)

If you have privacy concerns about using online tools:

### Use Tables Project

- **GitHub**: [inAudible-NG/tables](https://github.com/inAudible-NG/tables)
- **Method**: Offline rainbow table lookup
- **Privacy**: No account credentials sent anywhere
- **Drawback**: Requires downloading large rainbow tables

### Process

1. Download rainbow tables from the repository
2. Use the lookup tool with your Audible account hash
3. Find your activation bytes in the tables

**Note**: This method is more complex and requires technical knowledge.

---

## Method 4: From AAX File Directly (If You Already Have One)

If you already have an .aax file and know your Audible credentials, some tools can extract activation bytes directly:

### Using ffmpeg (experimental)

```bash
ffmpeg -i your-audiobook.aax 2>&1 | grep -i activation
```

**Note**: This usually doesn't work directly but may provide diagnostic info.

---

## Validation & Testing

### Valid Activation Bytes Format

```
✅ 1A2B3C4D  (8 hex characters)
✅ DEADBEEF  (all caps)
✅ cafebabe  (lowercase works too)
✅ 12345678  (numbers only)

❌ 1A2B3C4   (only 7 characters)
❌ XXXXXXXX  (not hex characters)
❌ 1A-2B-3C-4D (no dashes/spaces)
```

### Test Your Activation Bytes

Once you have your activation bytes, test them:

```bash
ffmpeg -activation_bytes YOUR_BYTES -i sample.aax -t 30 test.mp3
```

This converts first 30 seconds. If it works, your bytes are correct!

---

## Using Activation Bytes in This Converter

1. **Enter once per session**: The web interface will remember during your session
2. **Auto-detection**: If you upload a .aax file, the activation bytes field appears
3. **Validation**: The converter checks that your bytes are in the correct format
4. **Security**: Bytes are NOT stored permanently, only used for conversion

### Web Interface

1. Upload your .aax file
2. Activation bytes field appears automatically
3. Enter your 8-character code
4. Click "Convert to MP3"

---

## Security & Privacy

### Best Practices

- ✅ **Keep private**: Treat like a password
- ✅ **Use secure storage**: Password manager recommended
- ✅ **Don't share**: Unique to your account
- ✅ **HTTPS only**: Use encrypted connections when entering
- ❌ **Don't post publicly**: Never share in forums/GitHub issues
- ❌ **Don't email**: Use secure methods only

### What Happens to Your Activation Bytes?

In this converter:
1. Entered in web form
2. Sent encrypted over HTTPS (if configured)
3. Used only for the current conversion
4. Deleted after conversion completes
5. **Never stored permanently**
6. **Never logged to disk**

---

## Troubleshooting

### "Invalid activation bytes" Error

**Symptom**: Converter rejects your bytes

**Solutions**:
1. Check format: Must be exactly 8 hex characters
2. Remove spaces/dashes: `1A2B3C4D` not `1A 2B 3C 4D`
3. Try uppercase: Some tools are case-sensitive
4. Verify account: Must be from the correct Audible region

### "Activation bytes don't work for this file" Error

**Symptom**: Conversion fails even with correct bytes

**Possible causes**:
1. **Different account**: File purchased on different account
2. **Different region**: US bytes won't work on UK files (usually)
3. **Corrupted file**: Try re-downloading the audiobook
4. **Wrong format**: File might be .aaxc (newer format)

### "Tool won't retrieve my bytes" Error

**Solutions**:
1. **2FA**: Disable temporarily if possible
2. **Region**: Specify correct Audible region
3. **Password**: Reset if having issues
4. **Try different tool**: If one fails, try another method

---

## Alternative: Use Official Audible App

If you're uncomfortable with these methods:

### Audible App Can:
- Play audiobooks directly (no conversion needed)
- Download for offline listening
- Works on all major platforms

### Why Convert Then?

- ✅ Use in non-Audible players
- ✅ Play on devices without Audible app
- ✅ Archive format (MP3 is universal)
- ✅ Backup independently of Audible
- ✅ Transfer to any device

---

## FAQ

**Q: Is getting my activation bytes legal?**
A: Yes, when used to convert your own purchased content for personal use.

**Q: Will this violate Audible's Terms of Service?**
A: Technically yes, but it's for personal archival. Legal status varies by country.

**Q: Can I use someone else's activation bytes?**
A: No! They won't work for books purchased on your account.

**Q: Do activation bytes expire?**
A: No, they remain the same for your account indefinitely.

**Q: Can I have multiple sets of activation bytes?**
A: Only if you have multiple Audible accounts (different regions/accounts).

**Q: What if I change my Audible password?**
A: Your activation bytes remain the same!

**Q: Do I need activation bytes for every book?**
A: No! Same bytes work for all books purchased with that account.

**Q: What about .aa and .aaxc files?**
A: .aa (old format) needs no bytes. .aaxc (new format) uses different encryption.

---

## Tools Comparison

| Tool | Ease of Use | Privacy | Features | Maintenance |
|------|-------------|---------|----------|-------------|
| **audible-activator** | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Bytes only | Active |
| **audible-cli** | ⭐⭐⭐⭐ | ⭐⭐⭐ | Full library mgmt | Active |
| **Rainbow tables** | ⭐⭐ | ⭐⭐⭐⭐⭐ | Bytes only | Active |
| **Manual extraction** | ⭐ | ⭐⭐⭐⭐ | Advanced | N/A |

**Recommendation**: Use **audible-activator** for simplicity or **audible-cli** for additional features.

---

## Resources

### Official Tools
- [audible-activator](https://github.com/inAudible-NG/audible-activator)
- [audible-cli](https://github.com/mkb79/audible-cli)
- [Rainbow Tables](https://github.com/inAudible-NG/tables)

### Community
- [r/Audiobooks](https://reddit.com/r/audiobooks) - General audiobook discussion
- [MobileRead Forums](https://www.mobileread.com/) - DRM and format discussions

### Legal Information
- Research your local copyright laws regarding format-shifting
- Consult legal counsel if uncertain
- Respect content creators and publishers

---

## Quick Reference Card

```
┌─────────────────────────────────────────────┐
│ ACTIVATION BYTES QUICK REFERENCE            │
├─────────────────────────────────────────────┤
│ Format: 8 hex characters (0-9, A-F)        │
│ Example: 1A2B3C4D                          │
│                                             │
│ Get Bytes:                                  │
│ $ pip install audible-activator            │
│ $ audible-activator                        │
│                                             │
│ Test Bytes:                                 │
│ $ ffmpeg -activation_bytes YOUR_BYTES \    │
│     -i book.aax -t 30 test.mp3             │
│                                             │
│ Security: Treat like a password!           │
│ Privacy: Never share publicly              │
│ Legality: Personal use of owned content    │
└─────────────────────────────────────────────┘
```

---

**Remember**: Your activation bytes are YOUR credentials for YOUR audiobooks. Use responsibly and legally. 📚
