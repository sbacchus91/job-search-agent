let allLoadedJobs = [];

document.addEventListener("DOMContentLoaded", () => {
  loadSettings();
  loadJobs();
  loadStatus();
  setInterval(loadStatus, 10000);
});

async function loadSettings() {
  try {
    const resp = await fetch("/api/settings");
    const data = await resp.json();
    if (data.success && data.settings) {
      const s = data.settings;
      document.getElementById("cfg-recipient").value = s.recipient_email || "sbacchus91@gmail.com";
      document.getElementById("cfg-smtp-user").value = s.smtp_username || "";
      document.getElementById("cfg-smtp-pass").value = s.smtp_password || "";
      document.getElementById("cfg-roles").value = (s.target_roles || []).join(", ");
      document.getElementById("cfg-tech-kw").value = (s.keywords_technical || []).join(", ");
      document.getElementById("cfg-cust-kw").value = (s.keywords_customer || []).join(", ");
      
      document.getElementById("stat-recipient").innerText = s.recipient_email || "sbacchus91@gmail.com";
    }
  } catch (e) {
    console.error("Failed to load settings:", e);
  }
}

async function saveSettings(e) {
  e.preventDefault();
  const payload = {
    recipient_email: document.getElementById("cfg-recipient").value.trim(),
    smtp_username: document.getElementById("cfg-smtp-user").value.trim(),
    smtp_password: document.getElementById("cfg-smtp-pass").value.trim(),
    target_roles: document.getElementById("cfg-roles").value,
    keywords_technical: document.getElementById("cfg-tech-kw").value,
    keywords_customer: document.getElementById("cfg-cust-kw").value
  };

  try {
    const resp = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
    const data = await resp.json();
    if (data.success) {
      alert("Settings saved successfully!");
      loadSettings();
    } else {
      alert("Failed to save settings.");
    }
  } catch (e) {
    alert("Error saving settings: " + e.message);
  }
}

async function loadJobs() {
  const minScore = document.getElementById("filter-min-score").value;
  try {
    const resp = await fetch(`/api/jobs?min_score=${minScore}&limit=100`);
    const data = await resp.json();
    if (data.success) {
      allLoadedJobs = data.jobs || [];
      renderJobs(allLoadedJobs);
      updateStats(allLoadedJobs);
    }
  } catch (e) {
    console.error("Error loading jobs:", e);
  }
}

function updateStats(jobs) {
  document.getElementById("stat-total-jobs").innerText = jobs.length;
  const highMatch = jobs.filter(j => j.match_score >= 80).length;
  document.getElementById("stat-high-match").innerText = highMatch;
}

function renderJobs(jobs) {
  const container = document.getElementById("jobs-container");
  if (!jobs || jobs.length === 0) {
    container.innerHTML = `
      <div style="text-align:center; padding: 50px; background: var(--bg-card); border-radius: var(--radius-lg); border: 1px solid var(--border-color);">
        <p style="color: var(--text-muted); font-size: 16px;">No jobs found matching current filters.</p>
        <button class="btn btn-primary" style="margin-top: 14px;" onclick="triggerSearch(false)">Run Job Search Now</button>
      </div>
    `;
    return;
  }

  container.innerHTML = jobs.map(job => {
    const score = job.match_score || 0;
    const badgeClass = score >= 80 ? 'high' : score >= 65 ? 'medium' : 'normal';
    
    const techTags = (job.tech_tags || []).map(t => `<span class="tag tag-tech">${t}</span>`).join('');
    const custTags = (job.customer_tags || []).map(t => `<span class="tag tag-customer">${t}</span>`).join('');
    const roleTag = job.matched_role ? `<span class="tag tag-role">${job.matched_role}</span>` : '';

    return `
      <article class="job-card">
        <div class="job-card-header">
          <div>
            <a href="${job.url}" target="_blank" class="job-title">${escapeHtml(job.title)}</a>
            <div class="job-company">
              <strong>${escapeHtml(job.company || 'Unknown')}</strong> &bull; ${escapeHtml(job.location || 'Remote')}
            </div>
          </div>
          <span class="match-badge ${badgeClass}">${score}% Match</span>
        </div>

        <div class="tags-row">
          ${roleTag}
          ${techTags}
          ${custTags}
        </div>

        <div class="job-card-footer">
          <span class="job-source">Source: ${escapeHtml(job.source || 'Web')} ${job.emailed ? '&bull; 📧 Emailed' : ''}</span>
          <div style="display: flex; gap: 8px;">
            <button onclick="viewCoverLetter('${job.id}')" class="btn btn-secondary" style="font-size: 12px; padding: 6px 12px;">📄 Cover Letter</button>
            <a href="${job.url}" target="_blank" class="btn btn-primary" style="font-size: 12px; padding: 6px 12px;">View Posting &rarr;</a>
          </div>
        </div>
      </article>
    `;
  }).join('');
}

async function viewCoverLetter(jobId) {
  try {
    const resp = await fetch(`/api/cover-letter/${jobId}`);
    const data = await resp.json();
    if (data.success) {
      document.getElementById("cl-modal-title").innerText = `Cover Letter: ${data.title} at ${data.company}`;
      document.getElementById("cl-modal-body").value = data.content;
      document.getElementById("cl-modal-path").innerText = `Saved locally at: ${data.path}`;
      document.getElementById("cl-modal").style.display = "flex";
    } else {
      alert("Error loading cover letter: " + data.message);
    }
  } catch (e) {
    alert("Request failed: " + e.message);
  }
}

function closeCoverLetterModal() {
  document.getElementById("cl-modal").style.display = "none";
}

function copyCoverLetter() {
  const text = document.getElementById("cl-modal-body").value;
  navigator.clipboard.writeText(text).then(() => {
    alert("Cover Letter copied to clipboard!");
  });
}


function filterJobs() {
  const query = document.getElementById("filter-search").value.lowerCase || document.getElementById("filter-search").value.toLowerCase();
  if (!query) {
    renderJobs(allLoadedJobs);
    return;
  }
  const filtered = allLoadedJobs.filter(j => 
    (j.title && j.title.toLowerCase().includes(query)) ||
    (j.company && j.company.toLowerCase().includes(query)) ||
    (j.source && j.source.toLowerCase().includes(query))
  );
  renderJobs(filtered);
}

async function triggerSearch(sendEmail) {
  const btnSearchEmail = document.getElementById("btn-search-email");
  const btnSearchOnly = document.getElementById("btn-search-only");

  btnSearchEmail.disabled = true;
  btnSearchOnly.disabled = true;
  btnSearchEmail.innerHTML = `<span class="spinner"></span> Searching...`;

  try {
    const resp = await fetch("/api/search", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ send_email: sendEmail })
    });
    const data = await resp.json();
    if (data.success) {
      alert(data.message);
      loadStatus();
    } else {
      alert("Search trigger error: " + data.message);
    }
  } catch (e) {
    alert("Request failed: " + e.message);
  } finally {
    setTimeout(() => {
      btnSearchEmail.disabled = false;
      btnSearchOnly.disabled = false;
      btnSearchEmail.innerHTML = `<span>📧 Search & Email Digest Now</span>`;
      loadJobs();
      loadStatus();
    }, 3000);
  }
}

async function sendTestEmail() {
  try {
    const resp = await fetch("/api/send-email", { method: "POST" });
    const data = await resp.json();
    alert(data.message);
  } catch (e) {
    alert("Test email error: " + e.message);
  }
}

async function loadStatus() {
  try {
    const resp = await fetch("/api/status");
    const data = await resp.json();
    if (data.success) {
      const statusElem = document.getElementById("stat-status");
      if (data.is_searching) {
        statusElem.innerText = "Searching...";
        statusElem.style.color = "#38bdf8";
      } else {
        statusElem.innerText = "Idle";
        statusElem.style.color = "#34d399";
      }

      renderLogs(data.recent_runs || []);
    }
  } catch (e) {
    console.error("Error loading status:", e);
  }
}

function renderLogs(runs) {
  const container = document.getElementById("logs-container");
  if (!runs || runs.length === 0) {
    container.innerHTML = `<div style="color: var(--text-dim); font-size: 13px;">No runs recorded yet.</div>`;
    return;
  }

  container.innerHTML = runs.map(r => `
    <div class="log-item">
      <div style="display: flex; justify-content: space-between;">
        <span style="color: var(--text-muted);">${r.timestamp ? r.timestamp.substring(0, 16) : ''}</span>
        <span class="log-status ${r.status}">${r.status}</span>
      </div>
      <div style="margin-top: 4px; color: var(--text-main);">
        Found ${r.jobs_found} jobs (${r.new_jobs} new). ${escapeHtml(r.message || '')}
      </div>
    </div>
  `).join('');
}

function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
}
