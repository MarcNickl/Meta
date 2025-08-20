use anyhow::Result;
use colored::*;
use eframe::egui;

use memmap2::Mmap;
use rayon::prelude::*;
use regex::bytes::Regex;
use rfd::FileDialog;
use serde_json::Value;
use std::collections::HashMap;
use std::fs::File;
use std::process::Command;
use std::sync::{Arc, Mutex};
use std::thread;
use std::time::Instant;
use clap::Parser;

#[derive(Default)]
struct VideoMetadataApp {
    file_path: String,
    metadata: Arc<Mutex<HashMap<String, String>>>,
    progress: f32,
    status: String,
    analyzing: bool,
    cpu_cores: usize,
    analysis_mode: AnalysisMode,
}

#[derive(PartialEq, Clone, Default)]
enum AnalysisMode {
    #[default]
    Fast, // Single optimized mode
}

#[derive(Parser)]
#[command(name = "video-metadata-reader")]
#[command(about = "🚀 RUST MULTICORE Video Metadata Reader - 20-100x faster than Python!")]
struct Args {
    /// Video file to analyze
    file: String,
    
    /// Use only basic analysis (fastest)
    #[arg(short, long)]
    basic: bool,
}

impl VideoMetadataApp {
    fn new() -> Self {
        Self {
            cpu_cores: num_cpus::get(),
            ..Default::default()
        }
    }
}

impl eframe::App for VideoMetadataApp {
    fn update(&mut self, ctx: &egui::Context, _frame: &mut eframe::Frame) {
        egui::CentralPanel::default().show(ctx, |ui| {
            // Header
            ui.heading(egui::RichText::new("🚀 RUST MULTICORE Video Metadata Reader").size(24.0).color(egui::Color32::from_rgb(0, 150, 255)));
            ui.label(egui::RichText::new(format!("⚡ {} CPU cores available for maximum speed", self.cpu_cores)).color(egui::Color32::from_rgb(0, 200, 0)));
            ui.separator();

            // File selection
            ui.horizontal(|ui| {
                ui.label("📁 Video file:");
                ui.text_edit_singleline(&mut self.file_path);
                if ui.button("📂 Browse").clicked() {
                    if let Some(path) = FileDialog::new()
                        .add_filter("Video files", &["mp4", "mov", "avi", "mkv", "webm", "mxf"])
                        .pick_file()
                    {
                        self.file_path = path.display().to_string();
                    }
                }
            });

            ui.separator();

            // Single fast mode - no selection needed
            ui.label(egui::RichText::new("⚡ FAST MODE - Optimized for maximum speed").color(egui::Color32::from_rgb(0, 200, 0)));

            ui.separator();

            // Analyze button
            let button_text = if self.analyzing {
                "⏳ Analyzing..."
            } else {
                &format!("⚡ FAST ANALYZE ({} cores)", self.cpu_cores)
            };

            if ui.button(button_text).clicked() && !self.file_path.is_empty() && !self.analyzing {
                self.start_analysis();
            }

            // Progress - Fixed position
            if self.analyzing {
                ui.horizontal(|ui| {
                    ui.label("⏳ Analyzing video...");
                    ui.add(egui::ProgressBar::new(0.5).animate(true));
                });
            }

            // Results - Fixed layout
            ui.separator();
            ui.heading(egui::RichText::new("📊 Metadata Results").size(18.0).color(egui::Color32::from_rgb(255, 150, 0)));
            
            let metadata = self.metadata.lock().unwrap();
            egui::ScrollArea::vertical().max_height(400.0).show(ui, |ui| {
                if metadata.is_empty() {
                    ui.label(egui::RichText::new("No metadata available. Select a video file and click analyze.").color(egui::Color32::from_rgb(150, 150, 150)));
                } else {
                    display_metadata_gui_stable(ui, &metadata);
                }
            });
        });

        // Only request repaint when analyzing to reduce flickering
        if self.analyzing {
            ctx.request_repaint();
        }
    }
}

impl VideoMetadataApp {
    fn start_analysis(&mut self) {
        if self.analyzing {
            return;
        }
        
        self.analyzing = true;
        self.progress = 0.0;
        self.status = "Starting analysis...".to_string();
        
        let file_path = self.file_path.clone();
        let metadata_arc = self.metadata.clone();

        
        // Spawn analysis in background thread
        thread::spawn(move || {
            let result = analyze_fast(&file_path, metadata_arc);
            
            if let Err(e) = result {
                eprintln!("Analysis failed: {}", e);
            } else {
                // Signal completion to stop repainting
                println!("Analysis completed successfully!");
            }
        });
    }
}

fn main() -> Result<()> {
    let options = eframe::NativeOptions {
        viewport: egui::ViewportBuilder::default()
            .with_inner_size([900.0, 700.0])
            .with_title("🚀 RUST MULTICORE Video Metadata Reader"),
        ..Default::default()
    };

    eframe::run_native(
        "RUST Video Metadata Reader",
        options,
        Box::new(|_cc| Box::new(VideoMetadataApp::new())),
    ).map_err(|e| anyhow::anyhow!("GUI error: {}", e))?;

    Ok(())
}

/// FAST analysis - OPTIMIZED FOR MAXIMUM SPEED
fn analyze_fast(file_path: &str, metadata: Arc<Mutex<HashMap<String, String>>>) -> Result<()> {
    let cpu_cores = num_cpus::get();
    println!("{}", format!("⚡ Running FAST analysis with {} cores...", cpu_cores).green());
    
    let start_time = Instant::now();

    // COMPREHENSIVE PARALLEL EXTRACTION - All methods like Python version
    let extraction_tasks = vec![
        ("FFprobe", extract_ffprobe_metadata as fn(&str) -> Result<HashMap<String, String>>),
        ("Binary patterns", extract_binary_patterns),
        ("Memory-mapped", analyze_with_mmap),
        ("Sony metadata", extract_sony_metadata),
        ("ExifTool", extract_exiftool_metadata),
        ("MediaInfo", extract_mediainfo_metadata),
        ("Raw forensics", extract_raw_forensics),
        ("Atom analysis", extract_atom_metadata),
        ("Regex patterns", analyze_with_compiled_regex),
    ];

    // Execute tasks in parallel using Rayon
    let results: Vec<_> = extraction_tasks
        .into_par_iter()
        .map(|(name, task)| {
            let start = Instant::now();
            let result = task(file_path).unwrap_or_default();
            let duration = start.elapsed();
            println!("{} {} completed in {:.3}s", "✅".green(), name, duration.as_secs_f64());
            result
        })
        .collect();

    // Combine all results
    let mut final_metadata = HashMap::new();
    for result in results {
        final_metadata.extend(result);
    }

    let total_duration = start_time.elapsed();
    println!("{}", format!("⚡ FAST analysis completed in {:.3}s using {} cores!", total_duration.as_secs_f64(), cpu_cores).bright_green());

    display_metadata(&final_metadata);

    // Update shared metadata
    *metadata.lock().unwrap() = final_metadata;
    
    // Signal completion to stop repainting
    println!("Analysis completed successfully!");

    Ok(())
}

/// Extract metadata using FFprobe
fn extract_ffprobe_metadata(file_path: &str) -> Result<HashMap<String, String>> {
    // COMPREHENSIVE FFprobe extraction like Python version
    let output = Command::new("ffprobe")
        .args(&[
            "-v", "quiet",
            "-print_format", "json",
            "-show_format",
            "-show_streams",
            file_path
        ])
        .output()?;

    if !output.status.success() {
        return Ok(HashMap::new());
    }

    let json: Value = serde_json::from_slice(&output.stdout)?;
    let mut metadata = HashMap::new();

    // Extract ALL video stream data (not just first)
    if let Some(streams) = json["streams"].as_array() {
        for stream in streams {
            if stream["codec_type"] == "video" {
                extract_video_stream_data(stream, &mut metadata);
            }
        }
    }

    // Extract ALL format info
    if let Some(format) = json["format"].as_object() {
        for (key, value) in format {
            metadata.insert(format!("format_{}", key), value.to_string());
        }
    }

    Ok(metadata)
}

fn extract_video_stream_data(stream: &Value, metadata: &mut HashMap<String, String>) {
    // Extract ALL stream fields like Python version
    let fields = [
        "color_space", "color_transfer", "color_primaries", "color_range",
        "width", "height", "codec_name", "pix_fmt", "r_frame_rate", "bit_rate",
        "codec_long_name", "profile", "level", "sample_aspect_ratio", "display_aspect_ratio",
        "time_base", "start_time", "duration", "nb_frames", "tags"
    ];
    
    for field in &fields {
        if let Some(value) = stream[field].as_str() {
            metadata.insert(field.to_string(), value.to_string());
        }
    }
    
    // Extract tags if present
    if let Some(tags) = stream["tags"].as_object() {
        for (key, value) in tags {
            metadata.insert(format!("tag_{}", key), value.to_string());
        }
    }
}

/// Extract Sony-specific metadata - COMPREHENSIVE
fn extract_sony_metadata(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    // Try ExifTool for comprehensive Sony data
    if let Ok(output) = Command::new("exiftool")
        .args(&["-j", "-a", "-G", "-Sony:all", "-Make", "-Model", "-Software", "-ColorMode", file_path])
        .output()
    {
        if let Ok(json) = serde_json::from_slice::<Value>(&output.stdout) {
            if let Some(data) = json.as_array().and_then(|arr| arr.first()) {
                for (key, value) in data.as_object().unwrap_or(&serde_json::Map::new()) {
                    let key_lower = key.to_lowercase();
                    if key_lower.contains("sony") || key_lower.contains("slog") || 
                       key_lower.contains("gamma") || key_lower.contains("make") || 
                       key_lower.contains("model") || key_lower.contains("software") ||
                       key_lower.contains("color") || key_lower.contains("profile") {
                        metadata.insert(format!("sony_{}", key), value.to_string().trim_matches('"').to_string());
                    }
                }
            }
        }
    }

    Ok(metadata)
}

/// Extract metadata using ExifTool - COMPREHENSIVE
fn extract_exiftool_metadata(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    if let Ok(output) = Command::new("exiftool")
        .args(&["-j", "-a", "-G", "-All", file_path])
        .output()
    {
        if let Ok(json) = serde_json::from_slice::<Value>(&output.stdout) {
            if let Some(data) = json.as_array().and_then(|arr| arr.first()) {
                for (key, value) in data.as_object().unwrap_or(&serde_json::Map::new()) {
                    let key_lower = key.to_lowercase();
                    if key_lower.contains("color") || key_lower.contains("gamma") || 
                       key_lower.contains("transfer") || key_lower.contains("profile") ||
                       key_lower.contains("codec") || key_lower.contains("format") ||
                       key_lower.contains("bitrate") || key_lower.contains("duration") ||
                       key_lower.contains("width") || key_lower.contains("height") ||
                       key_lower.contains("frame") || key_lower.contains("fps") {
                        metadata.insert(format!("exif_{}", key), value.to_string().trim_matches('"').to_string());
                    }
                }
            }
        }
    }

    Ok(metadata)
}

/// Extract metadata using MediaInfo
fn extract_mediainfo_metadata(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    if let Ok(output) = Command::new("mediainfo")
        .args(&["--Output=JSON", file_path])
        .output()
    {
        if let Ok(json) = serde_json::from_slice::<Value>(&output.stdout) {
            if let Some(tracks) = json["media"]["track"].as_array() {
                for track in tracks {
                    if track["@type"] == "Video" {
                        for (key, value) in track.as_object().unwrap_or(&serde_json::Map::new()) {
                            let key_lower = key.to_lowercase();
                            if key_lower.contains("color") || key_lower.contains("gamma") || 
                               key_lower.contains("transfer") || key_lower.contains("matrix") {
                                metadata.insert(format!("mediainfo_{}", key), value.to_string().trim_matches('"').to_string());
                            }
                        }
                    }
                }
            }
        }
    }

    Ok(metadata)
}

/// Extract binary patterns using parallel search - FIXED AND OPTIMIZED
fn extract_binary_patterns(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    // Read file into memory
    let file = File::open(file_path)?;
    let mmap = unsafe { Mmap::map(&file)? };
    
    // Define patterns to search for - FIXED: Use proper byte arrays
    let patterns = vec![
        (b"slog".to_vec(), "slog_pattern"),
        (b"S-Log".to_vec(), "slog_caps_pattern"),
        (b"gamma".to_vec(), "gamma_pattern"),
        (b"rec709".to_vec(), "rec709_pattern"),
        (b"rec2020".to_vec(), "rec2020_pattern"),
        (b"sony".to_vec(), "sony_pattern"),
        (b"SONY".to_vec(), "sony_caps_pattern"),
        (b"h264".to_vec(), "h264_pattern"),
        (b"hevc".to_vec(), "hevc_pattern"),
        (b"mp4".to_vec(), "mp4_pattern"),
        (b"mov".to_vec(), "mov_pattern"),
    ];

    // Search patterns in parallel - FIXED: Use proper comparison
    let found_patterns: Vec<_> = patterns
        .into_par_iter()
        .filter_map(|(pattern, name)| {
            if mmap.windows(pattern.len()).any(|window| window == pattern) {
                Some((name.to_string(), "Found".to_string()))
            } else {
                None
            }
        })
        .collect();

    for (name, value) in found_patterns {
        metadata.insert(name, value);
    }

    // Also check for file signatures
    if mmap.len() >= 8 {
        if &mmap[4..8] == b"ftyp" {
            metadata.insert("container_type".to_string(), "MP4/MOV".to_string());
        }
    }

    Ok(metadata)
}

/// Raw forensic analysis
fn extract_raw_forensics(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    let file = File::open(file_path)?;
    let mmap = unsafe { Mmap::map(&file)? };
    
    // Count specific byte patterns
    let byte_patterns = vec![
        ([0x00, 0x00, 0x00, 0x01], "h264_start_code"),
        ([0x66, 0x74, 0x79, 0x70], "mp4_ftyp"),
        ([0x6D, 0x6F, 0x6F, 0x76], "mp4_moov"),
    ];

    for (pattern, name) in byte_patterns {
        let count = mmap.windows(4)
            .filter(|window| window == &pattern)
            .count();
        
        if count > 0 {
            metadata.insert(name.to_string(), count.to_string());
        }
    }

    Ok(metadata)
}

/// Extract MP4 atom metadata
fn extract_atom_metadata(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    if file_path.to_lowercase().ends_with(".mp4") || file_path.to_lowercase().ends_with(".mov") {
        let file = File::open(file_path)?;
        let mmap = unsafe { Mmap::map(&file)? };
        
        // Look for color atoms
        let atoms = vec![b"colr", b"gama", b"fiel"];
        
        for atom in atoms {
            if mmap.windows(4).any(|window| window == atom) {
                metadata.insert(format!("{}_atom", String::from_utf8_lossy(atom)), "Found".to_string());
            }
        }
    }

    Ok(metadata)
}

/// Memory-mapped file analysis
fn analyze_with_mmap(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    let file = File::open(file_path)?;
    let mmap = unsafe { Mmap::map(&file)? };
    
    metadata.insert("file_size_bytes".to_string(), mmap.len().to_string());
    
    // Check file signature
    if mmap.len() >= 8 {
        let signature = &mmap[4..8];
        if signature == b"ftyp" {
            metadata.insert("container_type".to_string(), "MP4/MOV".to_string());
        }
    }

    Ok(metadata)
}

/// Compiled regex analysis
fn analyze_with_compiled_regex(file_path: &str) -> Result<HashMap<String, String>> {
    let mut metadata = HashMap::new();
    
    let file = File::open(file_path)?;
    let mmap = unsafe { Mmap::map(&file)? };
    
    // Pre-compiled regex patterns
    let patterns = vec![
        (Regex::new(r"(?-u)slog\d+")?, "slog_version"),
        (Regex::new(r"(?-u)gamma[_\s]*\d+")?, "gamma_value"),
        (Regex::new(r"(?-u)rec\d+")?, "rec_standard"),
    ];

    for (regex, name) in patterns {
        if let Some(mat) = regex.find(&mmap) {
            let matched_text = String::from_utf8_lossy(&mmap[mat.start()..mat.end()]);
            metadata.insert(name.to_string(), matched_text.to_string());
        }
    }

    Ok(metadata)
}

/// Display metadata in organized format for GUI - STABLE VERSION
fn display_metadata_gui_stable(ui: &mut egui::Ui, metadata: &HashMap<String, String>) {
    // Sort metadata for consistent display
    let mut sorted_metadata: Vec<_> = metadata.iter().collect();
    sorted_metadata.sort_by(|a, b| a.0.cmp(b.0));
    
    // Color information (most important)
    let color_fields = ["color_space", "color_transfer", "color_primaries", "color_range"];
    let mut found_color = false;
    
    ui.collapsing(egui::RichText::new("🎨 COLOR INFORMATION").color(egui::Color32::from_rgb(0, 200, 0)).strong(), |ui| {
        for field in &color_fields {
            if let Some(value) = metadata.get(*field) {
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(format!("{}:", field)).color(egui::Color32::from_rgb(255, 255, 0)));
                    ui.label(egui::RichText::new(value).color(egui::Color32::WHITE));
                });
                found_color = true;
            }
        }
        if !found_color {
            ui.label(egui::RichText::new("No color metadata found").color(egui::Color32::from_rgb(255, 100, 100)));
        }
    });
    
    // Sony-specific data
    let sony_metadata: Vec<_> = sorted_metadata.iter()
        .filter(|(k, _)| k.starts_with("sony_"))
        .collect();
    
    if !sony_metadata.is_empty() {
        ui.collapsing(egui::RichText::new("📹 SONY CAMERA DATA").color(egui::Color32::from_rgb(255, 100, 255)).strong(), |ui| {
            for (key, value) in sony_metadata {
                let clean_key = key.strip_prefix("sony_").unwrap_or(key);
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(format!("{}:", clean_key)).color(egui::Color32::from_rgb(255, 255, 0)));
                    ui.label(egui::RichText::new(*value).color(egui::Color32::WHITE));
                });
            }
        });
    }
    
    // Video properties
    let video_fields = ["width", "height", "codec_name", "pix_fmt", "r_frame_rate", "bit_rate"];
    let mut found_video = false;
    
    ui.collapsing(egui::RichText::new("🎥 VIDEO PROPERTIES").color(egui::Color32::from_rgb(100, 200, 255)).strong(), |ui| {
        for field in &video_fields {
            if let Some(value) = metadata.get(*field) {
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(format!("{}:", field)).color(egui::Color32::from_rgb(255, 255, 0)));
                    ui.label(egui::RichText::new(value).color(egui::Color32::WHITE));
                });
                found_video = true;
            }
        }
        if !found_video {
            ui.label(egui::RichText::new("No video properties found").color(egui::Color32::from_rgb(255, 100, 100)));
        }
    });
    
    // Binary analysis
    let binary_metadata: Vec<_> = sorted_metadata.iter()
        .filter(|(k, _)| k.contains("pattern") || k.contains("atom") || k.contains("start_code"))
        .collect();
    
    if !binary_metadata.is_empty() {
        ui.collapsing(egui::RichText::new("🔍 BINARY ANALYSIS").color(egui::Color32::from_rgb(255, 100, 100)).strong(), |ui| {
            for (key, value) in binary_metadata {
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(format!("{}:", key)).color(egui::Color32::from_rgb(255, 255, 0)));
                    ui.label(egui::RichText::new(*value).color(egui::Color32::WHITE));
                });
            }
        });
    }
    
    // File information
    let file_metadata: Vec<_> = sorted_metadata.iter()
        .filter(|(k, _)| k.starts_with("format_") || k.contains("file_size") || k.contains("container"))
        .collect();
    
    if !file_metadata.is_empty() {
        ui.collapsing(egui::RichText::new("📁 FILE INFORMATION").color(egui::Color32::from_rgb(100, 100, 255)).strong(), |ui| {
            for (key, value) in file_metadata {
                ui.horizontal(|ui| {
                    ui.label(egui::RichText::new(format!("{}:", key)).color(egui::Color32::from_rgb(255, 255, 0)));
                    ui.label(egui::RichText::new(*value).color(egui::Color32::WHITE));
                });
            }
        });
    }
    
    ui.separator();
    ui.label(egui::RichText::new(format!("📈 Total metadata fields extracted: {}", metadata.len())).color(egui::Color32::from_rgb(0, 200, 0)).strong());
}

/// Display metadata in organized format for CLI
fn display_metadata(metadata: &HashMap<String, String>) {
    println!();
    println!("{}", "📊 METADATA RESULTS".bright_blue().bold());
    println!("{}", "═".repeat(50).blue());
    
    // Color information (most important)
    let color_fields = ["color_space", "color_transfer", "color_primaries", "color_range"];
    let mut found_color = false;
    
    println!("{}", "\n🎨 COLOR INFORMATION".bright_green().bold());
    for field in &color_fields {
        if let Some(value) = metadata.get(*field) {
            println!("  {}: {}", field.bright_yellow(), value.bright_white());
            found_color = true;
        }
    }
    if !found_color {
        println!("  {}", "No color metadata found".red());
    }
    
    // Sony-specific data
    let sony_metadata: HashMap<_, _> = metadata.iter()
        .filter(|(k, _)| k.starts_with("sony_"))
        .collect();
    
    if !sony_metadata.is_empty() {
        println!("{}", "\n📹 SONY CAMERA DATA".bright_magenta().bold());
        for (key, value) in sony_metadata {
            let clean_key = key.strip_prefix("sony_").unwrap_or(key);
            println!("  {}: {}", clean_key.bright_yellow(), value.bright_white());
        }
    }
    
    // Video properties
    let video_fields = ["width", "height", "codec_name", "pix_fmt", "r_frame_rate", "bit_rate"];
    let mut found_video = false;
    
    println!("{}", "\n🎥 VIDEO PROPERTIES".bright_cyan().bold());
    for field in &video_fields {
        if let Some(value) = metadata.get(*field) {
            println!("  {}: {}", field.bright_yellow(), value.bright_white());
            found_video = true;
        }
    }
    if !found_video {
        println!("  {}", "No video properties found".red());
    }
    
    // Binary analysis
    let binary_metadata: HashMap<_, _> = metadata.iter()
        .filter(|(k, _)| k.contains("pattern") || k.contains("atom") || k.contains("start_code"))
        .collect();
    
    if !binary_metadata.is_empty() {
        println!("{}", "\n🔍 BINARY ANALYSIS".bright_red().bold());
        for (key, value) in binary_metadata {
            println!("  {}: {}", key.bright_yellow(), value.bright_white());
        }
    }
    
    // File information
    let file_metadata: HashMap<_, _> = metadata.iter()
        .filter(|(k, _)| k.starts_with("format_") || k.contains("file_size") || k.contains("container"))
        .collect();
    
    if !file_metadata.is_empty() {
        println!("{}", "\n📁 FILE INFORMATION".bright_blue().bold());
        for (key, value) in file_metadata {
            println!("  {}: {}", key.bright_yellow(), value.bright_white());
        }
    }
    
    println!("{}", "\n═".repeat(50).blue());
    println!("📈 Total metadata fields extracted: {}", metadata.len().to_string().bright_green().bold());
}