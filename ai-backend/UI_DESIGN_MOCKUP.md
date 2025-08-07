# Medora AI - Medical Analysis Application UI Design

## 🎨 Design System

### Color Palette
- **Primary Blue**: `#2563EB` (Trust, Medical)
- **Secondary Green**: `#10B981` (Health, Success)
- **Accent Orange**: `#F59E0B` (Warning, Attention)
- **Neutral Gray**: `#6B7280` (Text, Secondary)
- **Background**: `#F8FAFC` (Light Gray)
- **White**: `#FFFFFF`
- **Error Red**: `#EF4444`

### Typography
- **Primary Font**: Inter (Modern, Readable)
- **Tamil Font**: Noto Sans Tamil (Excellent Tamil support)
- **Fallback**: System fonts

### Spacing & Layout
- **Container Max Width**: 1200px
- **Padding**: 24px (Desktop), 16px (Mobile)
- **Border Radius**: 12px (Cards), 8px (Buttons)
- **Shadow**: Subtle elevation with `box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1)`

---

## 📱 Main Application Layout

### Header Section
```
┌─────────────────────────────────────────────────────────────┐
│ 🏥 Medora AI    [Language: English ▼] [Profile] [Settings] │
├─────────────────────────────────────────────────────────────┤
```

### Navigation Tabs
```
┌─────────────┬─────────────┬─────────────┬─────────────┬─────────────┐
│ 📊 Reports  │ 💬 Chat     │ 📋 History  │ ⚙️ Settings │ 🆘 Emergency│
└─────────────┴─────────────┴─────────────┴─────────────┴─────────────┘
```

---

## 🏠 Dashboard (Main Screen)

### Left Panel - Upload & Analysis
```
┌─────────────────────────────────────────────────────────────┐
│ 📁 Upload Medical Report                                    │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ Drag & drop files here or click to browse              │ │
│ │ Supported: PDF, JPG, PNG, DOCX                         │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ 🔍 Analysis Options:                                       │
│ ☑️ Blood Test Analysis                                     │
│ ☑️ X-Ray Interpretation                                    │
│ ☑️ ECG Analysis                                            │
│ ☑️ General Health Query                                    │
│                                                             │
│ 🌐 Language: [English ▼] [Tamil] [Hindi] [Telugu]         │
│                                                             │
│ [🔍 Analyze Report]                                        │
└─────────────────────────────────────────────────────────────┘
```

### Right Panel - AI Response
```
┌─────────────────────────────────────────────────────────────┐
│ 🤖 AI Analysis Results                                      │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 📊 Report Summary                                        │
│ │                                                         │ │
│ │ 🔴 Critical Findings:                                    │
│ │ • Hemoglobin: 6.5 g/dL (Severely Low)                   │
│ │ • RBC Count: 1.79 M/mcL (Critical)                      │
│ │                                                         │ │
│ │ ⚠️ Recommendations:                                      │
│ │ • Immediate medical consultation required                │
│ │ • Blood transfusion may be necessary                    │
│ │ • Further testing recommended                           │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ 📋 Actions:                                                │
│ [📥 Download Report] [📧 Share] [🖨️ Print] [💾 Save]     │
└─────────────────────────────────────────────────────────────┘
```

---

## 💬 Chat Interface

### Chat Window
```
┌─────────────────────────────────────────────────────────────┐
│ 💬 Medical Assistant Chat                                   │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🤖 Medora AI: வணக்கம்! நான் உங்கள் சுகாதார உதவியாளர்.  │ │
│ │    எப்படி உதவ முடியும்?                                │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 👤 You: இரத்த சோகை என்றால் என்ன?                       │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 🤖 Medora AI: இரத்த சோகை என்பது இரத்தத்தில் போதுமான    │ │
│ │    அளவு ஆரோக்கியமான சிவப்பு இரத்த அணுக்கள் அல்லது    │ │
│ │    ஹீமோகுளோபின் இல்லாத நிலையாகும்...                   │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ 💬 Type your message... [🌐] [📎] [📤 Send]             │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## 📊 Report Analysis Screen

### Detailed Analysis View
```
┌─────────────────────────────────────────────────────────────┐
│ 📋 Blood Test Report - John Doe (ID: 12345)                │
│ Generated: 2025-07-04 | Language: Tamil                    │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│ │ Parameter   │ Value       │ Normal      │ Status      │   │
│ ├─────────────┼─────────────┼─────────────┼─────────────┤   │
│ │ Hemoglobin  │ 6.5 g/dL    │ 14.0-18.0   │ 🔴 Critical │   │
│ │ RBC Count   │ 1.79 M/mcL  │ 4.7-6.1     │ 🔴 Critical │   │
│ │ WBC Count   │ 5.2 K/mcL   │ 4.5-11.0    │ ✅ Normal   │   │
│ │ Platelets   │ 250 K/mcL   │ 150-450     │ ✅ Normal   │   │
│ └─────────────┴─────────────┴─────────────┴─────────────┘   │
│                                                             │
│ 📝 AI Analysis (Tamil):                                     │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ இந்த இரத்தப் பரிசோதனை முடிவுகள் கடுமையான இரத்த        │ │
│ │ சோகையை மிகத் தெளிவாகக் காட்டுகின்றன. ஹீமோகுளோபின்     │ │
│ │ அளவு 6.5 g/dL ஆக உள்ளது, இது இயல்பான அளவான 14.0-18.0  │ │
│ │ g/dL ஐ விட மிகவும் குறைவாகும்...                        │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ⚠️ Recommendations:                                         │
│ • உடனடி மருத்துவ ஆலோசனை தேவை                            │
│ • இரத்தம் ஏற்றுதல் தேவையாகலாம்                           │
│ • காரணத்தைக் கண்டறிய மேலும் பரிசோதனைகள்                │
│                                                             │
│ [📥 Download PDF] [📧 Email Report] [🖨️ Print]            │
└─────────────────────────────────────────────────────────────┘
```

---

## 🌐 Language Selection Modal

```
┌─────────────────────────────────────────────────────────────┐
│ 🌐 Select Language / மொழியைத் தேர்ந்தெடுக்கவும்              │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│ │ 🇺🇸 English  │ 🇮🇳 Hindi   │ 🇹🇳 Tamil    │ 🇹🇪 Telugu  │   │
│ │             │             │             │             │   │
│ └─────────────┴─────────────┴─────────────┴─────────────┘   │
│                                                             │
│ ┌─────────────┬─────────────┬─────────────┬─────────────┐   │
│ │ 🇧🇩 Bengali │ 🇲🇷 Marathi  │ 🇬🇺 Gujarati │ 🇰🇳 Kannada │   │
│ │             │             │             │             │   │
│ └─────────────┴─────────────┴─────────────┴─────────────┘   │
│                                                             │
│ [Cancel] [Apply Language]                                   │
└─────────────────────────────────────────────────────────────┘
```

---

## 📱 Mobile Responsive Design

### Mobile Layout (Portrait)
```
┌─────────────────────────┐
│ 🏥 Medora AI            │
│ [Menu] [Lang] [Profile] │
├─────────────────────────┤
│ 📁 Upload Report        │
│ ┌─────────────────────┐ │
│ │ 📎 Tap to upload    │ │
│ └─────────────────────┘ │
│                         │
│ 🔍 Analysis Type:       │
│ ☑️ Blood Test           │
│ ☑️ X-Ray                │
│                         │
│ 🌐 Language: [Tamil ▼]  │
│                         │
│ [🔍 Analyze]            │
│                         │
│ 🤖 AI Response:         │
│ ┌─────────────────────┐ │
│ │ வணக்கம்! நான்...   │ │
│ └─────────────────────┘ │
└─────────────────────────┘
```

---

## 🎯 Key UI Features

### 1. Accessibility Features
- **High Contrast Mode**: Toggle for better visibility
- **Font Size Adjustment**: A+, A-, Reset buttons
- **Screen Reader Support**: ARIA labels and semantic HTML
- **Keyboard Navigation**: Full keyboard accessibility

### 2. Language Support
- **RTL Support**: For languages like Arabic (future)
- **Font Loading**: Proper Tamil font loading
- **Language Persistence**: Remember user's language preference
- **Mixed Language Support**: Handle code-mixed content

### 3. Medical-Specific Features
- **Emergency Mode**: Red highlighting for critical results
- **Medical Disclaimer**: Always visible safety warnings
- **Professional Medical Tone**: Consistent healthcare messaging
- **Data Privacy**: Clear privacy indicators

### 4. Interactive Elements
- **Loading States**: Skeleton screens during AI processing
- **Progress Indicators**: Upload and analysis progress
- **Error Handling**: User-friendly error messages
- **Success Feedback**: Confirmation messages

---

## 🚀 Implementation Notes

### Frontend Framework Recommendations
- **React/Next.js**: For modern web development
- **Tailwind CSS**: For rapid styling
- **TypeScript**: For type safety
- **React Query**: For API state management

### Key Components to Build
1. **FileUpload**: Drag & drop with preview
2. **LanguageSelector**: Dropdown with flags
3. **AIChat**: Real-time chat interface
4. **ReportViewer**: PDF/image viewer
5. **AnalysisResults**: Structured data display
6. **EmergencyAlert**: Critical findings banner

### API Integration Points
- `/api/explain-report`: Upload and analyze reports
- `/api/chat`: Real-time chat with AI
- `/api/languages`: Get supported languages
- `/api/health`: Check AI provider status

---

## 📋 Development Checklist

- [ ] Set up React/Next.js project
- [ ] Implement responsive layout
- [ ] Add language selection
- [ ] Create file upload component
- [ ] Build chat interface
- [ ] Integrate with AI backend
- [ ] Add accessibility features
- [ ] Test with Tamil content
- [ ] Mobile optimization
- [ ] Performance optimization

This design provides a modern, accessible, and multilingual interface for your medical AI application! 