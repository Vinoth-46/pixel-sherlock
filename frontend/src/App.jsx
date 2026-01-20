import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import axios from 'axios';
import {
    Search,
    Upload,
    Image,
    Flame,
    Layers,
    AlertTriangle,
    CheckCircle,
    AlertCircle,
    RefreshCw,
    FileImage,
    Scan,
    Shield,
    Eye,
    Cpu,
    Radio,
    Zap,
    Activity
} from 'lucide-react';

const API_URL = 'http://localhost:8000';

function App() {
    const [file, setFile] = useState(null);
    const [preview, setPreview] = useState(null);
    const [results, setResults] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);
    const [activeTab, setActiveTab] = useState('tampering'); // 'tampering' or 'ai'

    const onDrop = useCallback((acceptedFiles) => {
        const selectedFile = acceptedFiles[0];
        if (selectedFile) {
            setFile(selectedFile);
            setPreview(URL.createObjectURL(selectedFile));
            setResults(null);
            setError(null);
        }
    }, []);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: {
            'image/jpeg': ['.jpg', '.jpeg'],
            'image/png': ['.png'],
            'image/webp': ['.webp']
        },
        maxFiles: 1,
        maxSize: 10 * 1024 * 1024 // 10MB
    });

    const analyzeImage = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post(`${API_URL}/analyze`, formData, {
                headers: {
                    'Content-Type': 'multipart/form-data'
                }
            });
            setResults(response.data);
        } catch (err) {
            console.error('Analysis error:', err);
            setError(err.response?.data?.detail || 'Analysis failed. Please try again.');
        } finally {
            setLoading(false);
        }
    };

    const resetAnalysis = () => {
        setFile(null);
        setPreview(null);
        setResults(null);
        setError(null);
        setActiveTab('tampering');
    };

    const getVerdictConfig = (confidence) => {
        switch (confidence) {
            case 'high':
                return {
                    class: 'verdict--high',
                    icon: <AlertTriangle className="verdict__icon" />,
                    color: '#ef4444'
                };
            case 'medium':
                return {
                    class: 'verdict--medium',
                    icon: <AlertCircle className="verdict__icon" />,
                    color: '#f59e0b'
                };
            default:
                return {
                    class: 'verdict--low',
                    icon: <CheckCircle className="verdict__icon" />,
                    color: '#10b981'
                };
        }
    };

    return (
        <div className="app">
            {/* Header */}
            <header className="header">
                <div className="header__logo">
                    <Search className="header__icon" />
                    <h1 className="header__title">Pixel-Sherlock</h1>
                </div>
                <p className="header__subtitle">
                    AI-Powered Image Forensic Analyzer • Detect Tampering & AI-Generated Images
                </p>
            </header>

            {/* Upload Section */}
            {!results && !loading && (
                <div
                    {...getRootProps()}
                    className={`upload-zone ${isDragActive ? 'upload-zone--active' : ''}`}
                >
                    <input {...getInputProps()} />
                    <Upload className="upload-zone__icon" />
                    <h2 className="upload-zone__title">
                        {isDragActive ? 'Drop your image here' : 'Upload Suspicious Image'}
                    </h2>
                    <p className="upload-zone__text">
                        Drag & drop an image or click to browse
                    </p>
                    <div className="upload-zone__formats">
                        JPEG • PNG • WebP • Max 10MB
                    </div>
                </div>
            )}

            {/* Preview & Analyze Button */}
            {file && !results && !loading && (
                <div style={{ marginTop: '2rem', textAlign: 'center' }}>
                    <div className="image-card" style={{ maxWidth: '500px', margin: '0 auto 1.5rem' }}>
                        <div className="image-card__header">
                            <FileImage className="image-card__icon" />
                            <span className="image-card__title">{file.name}</span>
                        </div>
                        <img src={preview} alt="Preview" className="image-card__image" />
                    </div>
                    <div style={{ display: 'flex', gap: '1rem', justifyContent: 'center' }}>
                        <button className="btn btn--primary" onClick={analyzeImage}>
                            <Scan size={18} />
                            Analyze Image
                        </button>
                        <button className="btn btn--secondary" onClick={resetAnalysis}>
                            <RefreshCw size={18} />
                            Choose Another
                        </button>
                    </div>
                </div>
            )}

            {/* Loading State */}
            {loading && (
                <div className="loading">
                    <div className="loading__spinner"></div>
                    <p className="loading__text">Performing forensic analysis...</p>
                    <div className="loading__progress">
                        <span className="loading__dot"></span>
                        <span className="loading__dot"></span>
                        <span className="loading__dot"></span>
                    </div>
                </div>
            )}

            {/* Error State */}
            {error && (
                <div className="error">
                    <AlertTriangle className="error__icon" />
                    <h3 className="error__title">Analysis Failed</h3>
                    <p className="error__message">{error}</p>
                    <button
                        className="btn btn--secondary"
                        onClick={resetAnalysis}
                        style={{ marginTop: '1rem' }}
                    >
                        Try Again
                    </button>
                </div>
            )}

            {/* Results Section */}
            {results && (
                <div className="results">
                    <div className="results__header">
                        <h2 className="results__title">
                            <Shield className="results__icon" size={24} />
                            Forensic Analysis Results
                        </h2>
                        <button className="btn btn--secondary" onClick={resetAnalysis}>
                            <RefreshCw size={18} />
                            Analyze Another Image
                        </button>
                    </div>

                    {/* Tab Navigation */}
                    <div className="tabs">
                        <button
                            className={`tab ${activeTab === 'tampering' ? 'tab--active' : ''}`}
                            onClick={() => setActiveTab('tampering')}
                        >
                            <Eye size={18} />
                            Tampering Detection (ELA)
                        </button>
                        <button
                            className={`tab ${activeTab === 'ai' ? 'tab--active' : ''}`}
                            onClick={() => setActiveTab('ai')}
                        >
                            <Cpu size={18} />
                            AI Generation Detection
                        </button>
                    </div>

                    {/* Warnings for edge cases */}
                    {results.warnings && results.warnings.length > 0 && (
                        <div className="warnings">
                            {results.warnings.map((warning, index) => (
                                <div key={index} className="warning-item">
                                    <AlertTriangle size={16} />
                                    {warning}
                                </div>
                            ))}
                        </div>
                    )}

                    {/* Tampering Detection Tab */}
                    {activeTab === 'tampering' && (
                        <>
                            {/* Verdict Banner */}
                            {results.scores && (
                                <div className={`verdict ${getVerdictConfig(results.scores.confidence).class}`}>
                                    {getVerdictConfig(results.scores.confidence).icon}
                                    <span>{results.scores.verdict}</span>
                                    <span className="verdict__score">
                                        {results.scores.tampering_score}%
                                    </span>
                                </div>
                            )}

                            {/* Image Comparison Grid */}
                            <div className="image-grid">
                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Image className="image-card__icon" />
                                        <span className="image-card__title">Original Image</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.original}`}
                                        alt="Original"
                                        className="image-card__image"
                                    />
                                </div>

                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Eye className="image-card__icon" />
                                        <span className="image-card__title">Error Level Analysis</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.ela}`}
                                        alt="ELA"
                                        className="image-card__image"
                                    />
                                </div>

                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Flame className="image-card__icon" />
                                        <span className="image-card__title">ELA Heatmap</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.heatmap}`}
                                        alt="Heatmap"
                                        className="image-card__image"
                                    />
                                </div>

                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Layers className="image-card__icon" />
                                        <span className="image-card__title">Overlay Analysis</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.overlay}`}
                                        alt="Overlay"
                                        className="image-card__image"
                                    />
                                </div>
                            </div>

                            {/* Statistics */}
                            {results.scores && (
                                <div className="stats-grid">
                                    <div className="stat-card">
                                        <div className="stat-card__label">Tampering Score</div>
                                        <div className="stat-card__value">{results.scores.tampering_score}%</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-card__label">Mean Error</div>
                                        <div className="stat-card__value">{results.scores.mean_error}</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-card__label">Std Deviation</div>
                                        <div className="stat-card__value">{results.scores.std_deviation}</div>
                                    </div>
                                    <div className="stat-card">
                                        <div className="stat-card__label">Suspicious Pixels</div>
                                        <div className="stat-card__value">{results.scores.suspicious_percentage}%</div>
                                    </div>
                                </div>
                            )}
                        </>
                    )}

                    {/* AI Detection Tab */}
                    {activeTab === 'ai' && results.ai_detection && (
                        <>
                            {/* AI Verdict Banner */}
                            <div className={`verdict ${getVerdictConfig(results.ai_detection.confidence).class}`}>
                                {getVerdictConfig(results.ai_detection.confidence).icon}
                                <span>{results.ai_detection.verdict}</span>
                                <span className="verdict__score">
                                    {results.ai_detection.ai_score}%
                                </span>
                            </div>

                            {/* AI Detection Images */}
                            <div className="image-grid">
                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Image className="image-card__icon" />
                                        <span className="image-card__title">Original Image</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.original}`}
                                        alt="Original"
                                        className="image-card__image"
                                    />
                                </div>

                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Radio className="image-card__icon" />
                                        <span className="image-card__title">FFT Spectrum</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.fft_spectrum}`}
                                        alt="FFT Spectrum"
                                        className="image-card__image"
                                    />
                                </div>

                                <div className="image-card">
                                    <div className="image-card__header">
                                        <Cpu className="image-card__icon" />
                                        <span className="image-card__title">AI Artifact Heatmap</span>
                                    </div>
                                    <img
                                        src={`data:image/png;base64,${results.ai_heatmap}`}
                                        alt="AI Heatmap"
                                        className="image-card__image"
                                    />
                                </div>
                            </div>

                            {/* AI Indicators */}
                            {results.ai_detection.indicators && results.ai_detection.indicators.length > 0 && (
                                <div className="indicators">
                                    <h3 className="indicators__title">
                                        <Zap size={18} />
                                        Detection Indicators
                                    </h3>
                                    <ul className="indicators__list">
                                        {results.ai_detection.indicators.map((indicator, index) => (
                                            <li key={index} className="indicators__item">
                                                <AlertCircle size={16} />
                                                {indicator}
                                            </li>
                                        ))}
                                    </ul>
                                </div>
                            )}

                            {/* Frequency Analysis Stats */}
                            {results.ai_detection.frequency_analysis && (
                                <div className="analysis-section">
                                    <h3 className="analysis-section__title">
                                        <Activity size={18} />
                                        Frequency Analysis
                                    </h3>
                                    <div className="stats-grid">
                                        <div className="stat-card">
                                            <div className="stat-card__label">Low Freq Energy</div>
                                            <div className="stat-card__value">{results.ai_detection.frequency_analysis.low_freq_energy}%</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">Mid Freq Energy</div>
                                            <div className="stat-card__value">{results.ai_detection.frequency_analysis.mid_freq_energy}%</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">High Freq Energy</div>
                                            <div className="stat-card__value">{results.ai_detection.frequency_analysis.high_freq_energy}%</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">Spectral Entropy</div>
                                            <div className="stat-card__value">{results.ai_detection.frequency_analysis.spectral_entropy}</div>
                                        </div>
                                    </div>
                                </div>
                            )}

                            {/* Noise Analysis Stats */}
                            {results.ai_detection.noise_analysis && (
                                <div className="analysis-section">
                                    <h3 className="analysis-section__title">
                                        <Activity size={18} />
                                        Noise Pattern Analysis
                                    </h3>
                                    <div className="stats-grid">
                                        <div className="stat-card">
                                            <div className="stat-card__label">Noise Mean</div>
                                            <div className="stat-card__value">{results.ai_detection.noise_analysis.noise_mean}</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">Noise Std Dev</div>
                                            <div className="stat-card__value">{results.ai_detection.noise_analysis.noise_std}</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">Noise Consistency</div>
                                            <div className="stat-card__value">{results.ai_detection.noise_analysis.noise_consistency}</div>
                                        </div>
                                        <div className="stat-card">
                                            <div className="stat-card__label">Texture Variance</div>
                                            <div className="stat-card__value">{results.ai_detection.noise_analysis.texture_variance}</div>
                                        </div>
                                    </div>
                                </div>
                            )}
                        </>
                    )}

                    {/* Metadata (shown in both tabs) */}
                    {results.metadata && (
                        <div className="metadata">
                            <h3 className="metadata__title">Image Metadata</h3>
                            <div className="metadata__grid">
                                <div className="metadata__item">
                                    <span className="metadata__label">Filename</span>
                                    <span className="metadata__value">{results.metadata.filename}</span>
                                </div>
                                <div className="metadata__item">
                                    <span className="metadata__label">Dimensions</span>
                                    <span className="metadata__value">{results.metadata.dimensions}</span>
                                </div>
                                <div className="metadata__item">
                                    <span className="metadata__label">File Size</span>
                                    <span className="metadata__value">{results.metadata.file_size_kb} KB</span>
                                </div>
                                <div className="metadata__item">
                                    <span className="metadata__label">ELA Quality</span>
                                    <span className="metadata__value">{results.metadata.ela_quality}%</span>
                                </div>
                            </div>
                        </div>
                    )}
                </div>
            )}
        </div>
    );
}

export default App;
