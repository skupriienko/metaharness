#![forbid(unsafe_code)]

use std::fs::{self, File};
use std::io::{BufReader, Read};
use std::path::Path;

pub const VERSION: &str = env!("CARGO_PKG_VERSION");
pub const MAX_SKILL_BYTES: u64 = 24_576;
pub const MAX_RULES_TOKENS: usize = 20_000;
pub const MAX_RULE_FILE_BYTES: u64 = 500_000;
pub const MAX_HOOK_CHARS: usize = 8_000;

#[derive(Debug, Clone, PartialEq, Eq)]
pub struct AuditSummary {
    pub status: String,
    pub rules_tokens_approx: usize,
    pub oversized_skills_count: usize,
    pub oversized_hooks_count: usize,
    pub findings: Vec<String>,
}

/// Streaming UTF-8 character counter (counts valid UTF-8 codepoints, replacing invalid sequences).
pub fn count_utf8_chars_streaming(path: &Path) -> std::io::Result<usize> {
    let file = File::open(path)?;
    let mut reader = BufReader::new(file);
    let mut buf = [0u8; 8192];
    let mut raw = Vec::new();
    loop {
        let n = reader.read(&mut buf)?;
        if n == 0 {
            break;
        }
        raw.extend_from_slice(&buf[..n]);
    }
    Ok(String::from_utf8_lossy(&raw).chars().count())
}

fn walk_dir_single_pass(
    root: &Path,
    cur: &Path,
    in_rules: bool,
    in_hooks: bool,
    rules_tokens: &mut usize,
    oversized_skills: &mut usize,
    oversized_hooks: &mut usize,
    findings: &mut Vec<String>,
) {
    let Ok(entries) = fs::read_dir(cur) else {
        return;
    };
    let mut paths: Vec<_> = entries.filter_map(|e| e.ok().map(|d| d.path())).collect();
    paths.sort();

    for path in paths {
        if path.is_dir() {
            let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
            walk_dir_single_pass(
                root,
                &path,
                in_rules || name == "rules",
                in_hooks || name == "hooks",
                rules_tokens,
                oversized_skills,
                oversized_hooks,
                findings,
            );
            continue;
        }
        if !path.is_file() {
            continue;
        }
        let fname = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
        let rel = path
            .strip_prefix(root)
            .map(|p| p.to_string_lossy().into_owned())
            .unwrap_or_else(|_| fname.to_string());
        let Ok(meta) = fs::metadata(&path) else {
            continue;
        };
        let size = meta.len();

        if fname == "SKILL.md" {
            if size > MAX_SKILL_BYTES {
                *oversized_skills += 1;
                findings.push(format!(
                    "Oversized skill: {} ({} > {})",
                    fname, size, MAX_SKILL_BYTES
                ));
            }
            continue;
        }

        if in_hooks {
            if size > MAX_RULE_FILE_BYTES {
                *oversized_hooks += 1;
                findings.push(format!(
                    "Oversized hook: {} ({} > {})",
                    rel, size, MAX_HOOK_CHARS
                ));
                continue;
            }
            if let Ok(chars) = count_utf8_chars_streaming(&path) {
                if chars > MAX_HOOK_CHARS {
                    *oversized_hooks += 1;
                    findings.push(format!(
                        "Oversized hook: {} ({} > {})",
                        rel, chars, MAX_HOOK_CHARS
                    ));
                }
            }
            continue;
        }

        if fname.ends_with(".md") && (in_rules || fname == "AGENTS.md" || fname == "GEMINI.md") {
            if size > MAX_RULE_FILE_BYTES {
                findings.push(format!(
                    "Rule file {} exceeds safe memory limit ({} bytes)",
                    fname, size
                ));
                continue;
            }
            if let Ok(chars) = count_utf8_chars_streaming(&path) {
                *rules_tokens += chars / 4;
            }
        }
    }
}

pub fn evaluate_directory(root_dir: &Path) -> AuditSummary {
    if !root_dir.is_dir() {
        return AuditSummary {
            status: "PASS".to_string(),
            rules_tokens_approx: 0,
            oversized_skills_count: 0,
            oversized_hooks_count: 0,
            findings: vec!["Directory does not exist; empty evaluation.".to_string()],
        };
    }

    let mut rules_tokens = 0usize;
    let mut oversized_skills = 0usize;
    let mut oversized_hooks = 0usize;
    let mut findings = Vec::new();

    walk_dir_single_pass(
        root_dir,
        root_dir,
        false,
        false,
        &mut rules_tokens,
        &mut oversized_skills,
        &mut oversized_hooks,
        &mut findings,
    );

    if rules_tokens > MAX_RULES_TOKENS {
        findings.push(format!(
            "Rules tokens (~{}) exceeded budget ceiling of {}",
            rules_tokens, MAX_RULES_TOKENS
        ));
    }

    let status = if findings.is_empty() {
        "PASS".to_string()
    } else {
        "DRIFT".to_string()
    };

    AuditSummary {
        status,
        rules_tokens_approx: rules_tokens,
        oversized_skills_count: oversized_skills,
        oversized_hooks_count: oversized_hooks,
        findings,
    }
}

fn json_escape(s: &str) -> String {
    let mut out = String::with_capacity(s.len() + 2);
    out.push('"');
    for ch in s.chars() {
        match ch {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if (c as u32) < 0x20 => out.push_str(&format!("\\u{:04x}", c as u32)),
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

pub fn handle_worker_request(payload: &str) -> String {
    if payload == "PING" {
        return format!("{{\"ok\":true,\"version\":{}}}", json_escape(VERSION));
    }
    if let Some(dir_str) = payload.strip_prefix("EVAL_DIR\n") {
        let summary = evaluate_directory(Path::new(dir_str.trim()));
        let findings_json: Vec<String> =
            summary.findings.iter().map(|f| json_escape(f)).collect();
        return format!(
            "{{\"ok\":true,\"status\":{},\"rules_tokens_approx\":{},\"oversized_skills_count\":{},\"oversized_hooks_count\":{},\"findings\":[{}]}}",
            json_escape(&summary.status),
            summary.rules_tokens_approx,
            summary.oversized_skills_count,
            summary.oversized_hooks_count,
            findings_json.join(",")
        );
    }
    "{\"ok\":false,\"error\":\"unknown command\"}".to_string()
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn make_temp_dir(label: &str) -> std::path::PathBuf {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        let dir = std::env::temp_dir().join(format!("l2_mh_test_{}_{}", label, nanos));
        fs::create_dir_all(&dir).expect("create temp dir");
        dir
    }

    #[test]
    fn test_skill_under_rules_not_double_counted() {
        let root = make_temp_dir("no_double");
        let rules_skill = root.join("rules").join("nested");
        fs::create_dir_all(&rules_skill).unwrap();
        fs::write(rules_skill.join("SKILL.md"), "A".repeat(400)).unwrap();
        let res = evaluate_directory(&root);
        assert_eq!(res.status, "PASS");
        assert_eq!(res.rules_tokens_approx, 0);
        let _ = fs::remove_dir_all(&root);
    }

    #[test]
    fn test_hook_8000_char_ceiling() {
        let root = make_temp_dir("hook_cap");
        let hooks_dir = root.join("hooks");
        fs::create_dir_all(&hooks_dir).unwrap();
        fs::write(hooks_dir.join("pre_tool.py"), "x".repeat(8001)).unwrap();
        let res = evaluate_directory(&root);
        assert_eq!(res.status, "DRIFT");
        assert_eq!(res.oversized_hooks_count, 1);
        let _ = fs::remove_dir_all(&root);
    }

    #[test]
    fn test_streaming_utf8_char_counter() {
        let root = make_temp_dir("utf8");
        let fpath = root.join("sample.md");
        fs::write(&fpath, "Привіт! 🚀").unwrap();
        let count = count_utf8_chars_streaming(&fpath).unwrap();
        assert_eq!(count, 9);
        let _ = fs::remove_dir_all(&root);
    }

    #[test]
    fn test_worker_protocol_roundtrip() {
        let ping = handle_worker_request("PING");
        assert!(ping.contains("\"ok\":true"));
        let eval = handle_worker_request("EVAL_DIR\n/nonexistent_l2_meta_harness_dir");
        assert!(eval.contains("\"status\":\"PASS\""));
    }
}
