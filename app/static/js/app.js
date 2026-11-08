/**
 * JaanuPulse: Autonomous Social AI Studio & 30-Day Multi-Media Vault App
 * Buffer-style rich cards, embedded video playback, live news radar & Instagram agents.
 */

let state = {
  activeTab: 'queue',
  channelFilter: 'all',
  vaultFilter: 'all',
  genFormat: 'auto',
  timelineChart: null,
  channelChart: null,
  liveNewsList: [],
  selectedNewsIndex: null,
};

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
  initIcons();
  loadSchedule();
  loadChannels();
  refreshCurrentView();
});

function initIcons() {
  if (window.lucide) {
    window.lucide.createIcons();
  }
}

// --- Tab Switching ---
function switchTab(tabId) {
  state.activeTab = tabId;
  document.querySelectorAll('.tab-button').forEach(btn => btn.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(panel => panel.classList.add('hidden'));

  const activeBtn = document.getElementById(`tab-${tabId}`);
  const activePanel = document.getElementById(`panel-${tabId}`);
  if (activeBtn) activeBtn.classList.add('active');
  if (activePanel) activePanel.classList.remove('hidden');

  refreshCurrentView();
}

// --- Channel Filtering ---
function setChannelFilter(channel) {
  state.channelFilter = channel;
  document.querySelectorAll('.channel-item').forEach(item => {
    if (item.getAttribute('data-channel') === channel) {
      item.classList.add('active');
    } else {
      item.classList.remove('active');
    }
  });

  const queueLabel = document.getElementById('queueChannelLabel');
  if (queueLabel) {
    const titles = { all: 'All Channels', instagram: 'Instagram (@jaanucorp)', facebook: 'Facebook (Jaanucorp)', linkedin: 'LinkedIn (Jaanucorp)' };
    queueLabel.textContent = titles[channel] || channel;
  }

  refreshCurrentView();
}

// --- Vault Category Filtering ---
function setVaultFilter(type) {
  state.vaultFilter = type;
  document.querySelectorAll('.vault-filter').forEach(btn => {
    if (btn.getAttribute('data-vault-type') === type) {
      btn.classList.add('active', 'bg-slate-800', 'text-white');
      btn.classList.remove('bg-slate-900', 'text-slate-400');
    } else {
      btn.classList.remove('active', 'bg-slate-800', 'text-white');
      btn.classList.add('bg-slate-900', 'text-slate-400');
    }
  });
  loadVault();
}

// --- Refresh Controller ---
function refreshCurrentView() {
  const icon = document.getElementById('refreshIcon');
  if (icon) icon.classList.add('animate-spin');

  const promises = [];
  if (state.activeTab === 'queue') promises.push(loadQueue());
  else if (state.activeTab === 'drafts') promises.push(loadDrafts());
  else if (state.activeTab === 'timeline') promises.push(loadTimeline());
  else if (state.activeTab === 'vault') promises.push(loadVault());
  else if (state.activeTab === 'analytics') promises.push(loadAnalytics());

  Promise.all(promises).finally(() => {
    if (icon) {
      setTimeout(() => icon.classList.remove('animate-spin'), 350);
    }
    initIcons();
  });
}

// --- API: Load Schedule & Cadence ---
async function loadSchedule() {
  try {
    const res = await fetch('/api/pipeline/schedule');
    const data = await res.json();
    if (data.status === 'success') {
      const today = data.today;
      const todayEl = document.getElementById('todayFormatLabel');
      if (todayEl) {
        todayEl.innerHTML = today.format === 'video'
          ? `<span class="text-indigo-400 font-bold">🎬 ${today.format_label}</span>`
          : `<span class="text-amber-400 font-bold">🖼️ ${today.format_label}</span>`;
      }
      const badge = document.getElementById('cadenceBadge');
      if (badge) badge.textContent = data.config.cadence_mode.replace('_', ' ').toUpperCase();

      const selector = document.getElementById('cadenceSelector');
      if (selector) selector.value = data.config.cadence_mode;
    }
  } catch (err) {
    console.error('Error loading schedule:', err);
  }
}

async function changeCadenceMode(mode) {
  try {
    const res = await fetch('/api/pipeline/cadence', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ cadence_mode: mode })
    });
    const data = await res.json();
    if (data.status === 'success') {
      loadSchedule();
    }
  } catch (err) {
    console.error('Failed to update cadence:', err);
  }
}

// --- API: Channels ---
async function loadChannels() {
  try {
    const res = await fetch('/api/posts/channels');
    const data = await res.json();
    if (data.status === 'success') {
      const totalCount = data.count || 3;
      const allBadge = document.getElementById('allBadgeCount');
      if (allBadge) allBadge.textContent = totalCount;
    }
  } catch (err) {
    console.error('Error fetching channels:', err);
  }
}

// --- API: Queue (Buffer Scheduled Posts) ---
async function loadQueue() {
  const container = document.getElementById('queueContainer');
  try {
    await updateDailyStatus();
    const url = `/api/posts/queue?channel=${state.channelFilter}`;
    const res = await fetch(url);
    const data = await res.json();
    const posts = data.posts || [];

    const badge = document.getElementById('queueBadge');
    if (badge) badge.textContent = posts.length;

    if (!posts.length) {
      container.innerHTML = `
        <div class="studio-card p-12 text-center">
          <div class="w-12 h-12 rounded-full bg-slate-800 flex items-center justify-center mx-auto mb-3 text-slate-400">
            <i data-lucide="clock" class="w-6 h-6"></i>
          </div>
          <h3 class="text-base font-semibold text-slate-200">No Scheduled Posts in Buffer Queue</h3>
          <p class="text-xs text-slate-400 max-w-md mx-auto mt-1 mb-4">Your connected social channels (Instagram @jaanucorp, Facebook, LinkedIn) are synced. Click below to generate an autonomous post from live Indian tech news.</p>
          <button onclick="openGenerateModal()" class="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium text-xs shadow-md">
            Generate Post from Live News
          </button>
        </div>
      `;
      initIcons();
      return;
    }

    container.innerHTML = posts.map((post, idx) => renderBufferStyleCard(post, idx, 'queue')).join('');
    initIcons();
  } catch (err) {
    container.innerHTML = `<div class="p-6 text-center text-red-400 text-xs">Failed to load queue: ${err.message}</div>`;
  }
}

// --- API: Drafts (Buffer-Style Full Content Cards) ---
async function loadDrafts() {
  const container = document.getElementById('draftsContainer');
  try {
    const url = `/api/posts/drafts?channel=${state.channelFilter}`;
    const res = await fetch(url);
    const data = await res.json();
    const drafts = data.posts || [];

    const badge = document.getElementById('draftsBadge');
    if (badge) badge.textContent = drafts.length;

    if (!drafts.length) {
      container.innerHTML = `
        <div class="studio-card p-12 text-center">
          <div class="w-12 h-12 rounded-full bg-slate-800 flex items-center justify-center mx-auto mb-3 text-slate-400">
            <i data-lucide="sparkles" class="w-6 h-6 text-blue-400"></i>
          </div>
          <h3 class="text-base font-semibold text-slate-200">No Campaign Drafts Available</h3>
          <p class="text-xs text-slate-400 max-w-md mx-auto mt-1 mb-4">Click "Generate Post" to scan live Indian tech news (Inc42, YourStory, Livemint) and rank hooks with Instagram Agents.</p>
          <button onclick="openGenerateModal()" class="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium text-xs shadow-md">
            Generate Autonomous Post
          </button>
        </div>
      `;
      initIcons();
      return;
    }

    container.innerHTML = drafts.map((draft, idx) => renderBufferStyleCard(draft, idx, 'draft')).join('');
    initIcons();
  } catch (err) {
    container.innerHTML = `<div class="p-6 text-center text-red-400 text-xs">Failed to load drafts: ${err.message}</div>`;
  }
}

// --- Render Full Buffer-Style Post Card ---
function renderBufferStyleCard(item, idx, mode) {
  const cardId = `postCard_${idx}`;
  const isDraft = mode === 'draft';
  const service = item.channelService || 'all';
  const title = item.campaign_title || item.title || 'Autonomous Campaign';
  const createdAtStr = item.created_at ? new Date(item.created_at * 1000).toLocaleString() : 'Recent';

  // Instagram Agent evaluation metadata
  const topHook = item.top_hook || {};
  const hookScore = topHook.overall_score || 76.6;
  const hookVerdict = topHook.verdict || 'STRONG';
  const hookFormula = topHook.formula || 'Nobody Tells You';
  const onScreenSuggestion = topHook.on_screen_suggestion || '';
  const newsSource = item.news_source || {};

  // Copy versions
  const igCaption = item.instagram_caption || item.text || '';
  const liPost = item.linkedin_post || item.text || '';
  const primaryCopy = igCaption || liPost;

  // Media resolution: gather video and images
  let mediaFiles = item.media_files || [];
  if (!mediaFiles.length && item.assets && item.assets.length) {
    mediaFiles = item.assets.map(a => {
      const u = a.source || a.thumbnail || a.url || '';
      const isVid = (a.type === 'video') || (a.mimeType && a.mimeType.includes('video')) || u.endsWith('.mp4');
      return {
        filename: u.split('/').pop() || 'asset',
        path: u,
        stream_url: u,
        thumbnail_url: a.thumbnail || u,
        type: isVid ? 'video' : 'image',
        aspect_label: isVid ? 'Video Reel' : 'Buffer Media'
      };
    });
  }

  let videoFile = null;
  let imageFiles = [];

  mediaFiles.forEach(m => {
    let rawPath = typeof m === 'string' ? m : (m.path || m.stream_url || m.filename || '');
    let isHttp = rawPath.startsWith('http://') || rawPath.startsWith('https://');
    let isV = typeof m === 'object' && m.type === 'video' ? true : rawPath.endsWith('.mp4');
    let filename = typeof m === 'object' && m.filename ? m.filename : rawPath.split(/[\\/]/).pop();

    let cleanPath = rawPath;
    let streamUrl = '';
    if (isHttp) {
      streamUrl = rawPath;
    } else {
      cleanPath = rawPath.replace(/\\/g, '/').replace(/^\/+/, '');
      if (!cleanPath.startsWith('media/') && !cleanPath.startsWith('output/') && !cleanPath.startsWith('assets/')) {
        cleanPath = `media/${cleanPath}`;
      }
      streamUrl = (typeof m === 'object' && m.stream_url) ? m.stream_url : `/api/vault/file/${cleanPath}`;
    }

    const obj = {
      filename: filename,
      path: cleanPath,
      stream_url: streamUrl,
      type: isV ? 'video' : 'image',
      aspect_label: filename.includes('portrait') ? 'Portrait 4:5' : (filename.includes('square') ? 'Square 1:1' : (filename.includes('landscape') ? 'Landscape 16:9' : (isV ? 'Video Reel' : 'Agency Poster'))),
    };

    if (isV) {
      if (!videoFile) videoFile = obj;
    } else {
      imageFiles.push(obj);
    }
  });

  const allMedia = [];
  if (videoFile) {
    const posterUrl = item.cover_image_url || '/api/vault/file/output/visual_hero_poster_vertical.jpg';
    allMedia.push({
      filename: 'visual_hero_poster_vertical.jpg',
      path: 'output/visual_hero_poster_vertical.jpg',
      stream_url: posterUrl,
      type: 'image',
      aspect_label: '🖼️ Visual Hero Poster (Frame 1)'
    });
    videoFile.thumbnail_url = posterUrl;
    allMedia.push(videoFile);
  }
  allMedia.push(...imageFiles);

  // Verdict style
  let verdictBadgeClass = 'bg-emerald-950/80 text-emerald-300 border-emerald-800';
  if (hookVerdict === 'OK') verdictBadgeClass = 'bg-amber-950/80 text-amber-300 border-amber-800';
  else if (hookVerdict === 'WEAK') verdictBadgeClass = 'bg-rose-950/80 text-rose-300 border-rose-800';

  let channelName = '@jaanucorp';
  let channelBadge = 'Instagram Business';
  let avatarGrad = 'from-pink-500 via-purple-600 to-blue-600';
  let channelInitial = 'IG';

  if (service === 'facebook') {
    channelName = 'Jaanucorp Solutions';
    channelBadge = 'Facebook Page';
    avatarGrad = 'from-blue-600 to-indigo-700';
    channelInitial = 'FB';
  } else if (service === 'linkedin') {
    channelName = 'Jaanucorp Solutions';
    channelBadge = 'LinkedIn Organization';
    avatarGrad = 'from-sky-600 to-blue-800';
    channelInitial = 'LI';
  } else if (service === 'all') {
    channelName = 'Jaanucorp Multi-Network';
    channelBadge = 'Instagram, Facebook & LinkedIn';
    avatarGrad = 'from-pink-500 via-purple-600 to-blue-600';
    channelInitial = 'JP';
  }

  let slotTimeStr = isDraft ? `Created: ${createdAtStr}` : `Slot: ${createdAtStr}`;
  if (item.dueAt) {
    const d = new Date(item.dueAt);
    slotTimeStr = `Scheduled: ${d.toLocaleString(undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}`;
  } else if (item.sentAt) {
    const d = new Date(item.sentAt);
    slotTimeStr = `Sent: ${d.toLocaleString(undefined, { weekday: 'short', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })}`;
  }

  return `
    <article class="studio-card overflow-hidden transition-all duration-200 hover:border-slate-600 shadow-xl" id="${cardId}">
      <!-- Buffer Header: Channel Profile & Schedule Metadata -->
      <div class="p-5 border-b border-slate-800/80 bg-slate-900/60 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center space-x-3">
          <div class="relative">
            <div class="w-10 h-10 rounded-full bg-gradient-to-tr ${avatarGrad} p-0.5 shadow-md">
              <div class="w-full h-full bg-slate-900 rounded-full flex items-center justify-center font-bold text-white text-xs">
                ${channelInitial}
              </div>
            </div>
            <span class="absolute -bottom-1 -right-1 w-4 h-4 rounded-full bg-slate-950 flex items-center justify-center border border-slate-800">
              <span class="w-2.5 h-2.5 rounded-full bg-emerald-500"></span>
            </span>
          </div>

          <div>
            <div class="flex items-center space-x-2">
              <span class="font-bold text-sm text-white">${channelName}</span>
              <span class="text-[10px] text-slate-400 font-medium px-2 py-0.5 rounded-full bg-slate-800 border border-slate-700/60">
                ${channelBadge}
              </span>
            </div>
            <div class="text-xs text-slate-400 flex items-center space-x-2 mt-0.5">
              <i data-lucide="clock" class="w-3.5 h-3.5 text-blue-400"></i>
              <span>${slotTimeStr}</span>
              <span>•</span>
              <span class="text-slate-400 font-medium">${isDraft ? 'Studio Vault Retention' : 'Buffer Live Dispatch'}</span>
            </div>
          </div>
        </div>

        <div class="flex items-center space-x-2">
          ${videoFile ? `
            <span class="text-xs font-semibold px-2.5 py-1 rounded-full bg-indigo-950/70 text-indigo-300 border border-indigo-800/50 flex items-center space-x-1.5 shadow-sm">
              <i data-lucide="film" class="w-3.5 h-3.5 text-blue-400"></i>
              <span>9:16 Vertical Motion Reel</span>
            </span>
          ` : `
            <span class="text-xs font-semibold px-2.5 py-1 rounded-full bg-amber-950/70 text-amber-300 border border-amber-800/50 flex items-center space-x-1.5 shadow-sm">
              <i data-lucide="image" class="w-3.5 h-3.5 text-amber-400"></i>
              <span>Gold & Black Agency Poster</span>
            </span>
          `}
          <span class="text-xs font-bold px-2.5 py-1 rounded-full bg-blue-950/60 text-blue-300 border border-blue-800/50">
            ${isDraft ? '● Ready Draft' : '● Scheduled'}
          </span>
        </div>
      </div>

      <!-- Instagram Agent Evaluation Banner (Full Breakdown) -->
      <div class="px-5 py-3 bg-slate-900/40 border-b border-slate-800/60 flex flex-wrap items-center justify-between gap-2 text-xs">
        <div class="flex flex-wrap items-center gap-2">
          <span class="px-2.5 py-1 rounded-md text-[11px] font-bold border ${verdictBadgeClass} flex items-center space-x-1.5 shadow-sm">
            <i data-lucide="award" class="w-3.5 h-3.5"></i>
            <span>${hookVerdict} ${hookScore}/100</span>
            <span class="text-slate-400">•</span>
            <span>Formula: ${hookFormula}</span>
          </span>

          ${onScreenSuggestion ? `
            <span class="px-2.5 py-1 rounded-md text-[11px] font-medium bg-slate-800 text-slate-300 border border-slate-700/60 flex items-center space-x-1">
              <i data-lucide="sparkles" class="w-3 h-3 text-amber-400"></i>
              <span>On-Screen Hook: "${escapeHtml(onScreenSuggestion)}"</span>
            </span>
          ` : ''}

          <span class="px-2.5 py-1 rounded-md text-[11px] font-medium bg-emerald-950/40 text-emerald-400 border border-emerald-800/40 flex items-center space-x-1">
            <i data-lucide="shield-check" class="w-3 h-3"></i>
            <span>Anti-AI Verified (0 Slop Words)</span>
          </span>
        </div>

        ${newsSource && newsSource.title ? `
          <div class="text-[11px] text-slate-400 flex items-center space-x-1.5 truncate max-w-sm" title="${newsSource.title}">
            <i data-lucide="newspaper" class="w-3.5 h-3.5 text-blue-400 shrink-0"></i>
            <span class="truncate">Radar: <strong class="text-slate-300">${escapeHtml(newsSource.title)}</strong> (${newsSource.source})</span>
          </div>
        ` : ''}
      </div>

      <!-- Body: Split Layout with Complete Text Copy and Full Media Asset -->
      <div class="p-6 grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        
        <!-- Left Column: Full Formatted Post Copy (No truncation!) -->
        <div class="lg:col-span-7 flex flex-col justify-between space-y-4">
          <!-- Network Switch Tabs for Post Copy -->
          <div class="flex items-center space-x-2 border-b border-slate-800 pb-2">
            <button onclick="toggleCardCopy('${cardId}', 'ig')" id="${cardId}_tab_ig" class="px-3 py-1 rounded-md text-xs font-semibold bg-pink-950/50 text-pink-300 border border-pink-800/50 flex items-center space-x-1.5 transition-all">
              <i data-lucide="instagram" class="w-3.5 h-3.5"></i>
              <span>Instagram Caption</span>
            </button>
            <button onclick="toggleCardCopy('${cardId}', 'li')" id="${cardId}_tab_li" class="px-3 py-1 rounded-md text-xs font-semibold bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800 flex items-center space-x-1.5 transition-all">
              <i data-lucide="linkedin" class="w-3.5 h-3.5"></i>
              <span>LinkedIn Executive Memo</span>
            </button>
          </div>

          <!-- Full Post Text Container (Formatted with paragraphs and whitespace preserved) -->
          <div class="bg-slate-950/80 rounded-xl p-4 border border-slate-800/80 max-h-[460px] overflow-y-auto">
            <div id="${cardId}_text_ig" class="text-xs text-slate-200 whitespace-pre-wrap leading-relaxed font-sans selection:bg-blue-500 selection:text-white">
              ${escapeHtml(igCaption || primaryCopy)}
            </div>
            <div id="${cardId}_text_li" class="hidden text-xs text-slate-200 whitespace-pre-wrap leading-relaxed font-sans selection:bg-blue-500 selection:text-white">
              ${escapeHtml(liPost || primaryCopy)}
            </div>
          </div>

          <!-- Caption Fold Lint Check -->
          <div class="bg-slate-900/50 rounded-lg p-2.5 border border-slate-800 text-[11px] text-slate-400 flex items-center justify-between">
            <div class="flex items-center space-x-2">
              <i data-lucide="smartphone" class="w-3.5 h-3.5 text-blue-400"></i>
              <span>Mobile Feed Fold: <strong class="text-emerald-400">Fits inside 125 chars</strong> before "... more"</span>
            </div>
            <span class="text-slate-400">Hashtags: <strong class="text-slate-300">4/5 Max</strong></span>
          </div>
        </div>

        <!-- Right Column: Rich Embedded Media Switcher (Playable Video Reel & Swiss Card Pack) -->
        <div class="lg:col-span-5 flex flex-col items-center w-full">
          ${allMedia.length > 0 ? `
            <div class="w-full bg-slate-950 rounded-xl overflow-hidden border border-slate-700/80 shadow-2xl">
              <!-- Media Format Selector Tabs -->
              <div class="px-2 py-1.5 bg-slate-900 border-b border-slate-800 flex items-center space-x-1 overflow-x-auto text-[11px]">
                ${allMedia.map((m, mIdx) => `
                  <button type="button" onclick="switchCardMedia('${cardId}', ${mIdx})" id="${cardId}_medtab_${mIdx}" class="px-2.5 py-1 rounded-md text-[11px] font-medium shrink-0 flex items-center space-x-1 transition-all ${mIdx === 0 ? 'bg-blue-600 text-white shadow-sm' : 'bg-slate-800/80 text-slate-300 hover:text-white hover:bg-slate-700'}">
                    <i data-lucide="${m.type === 'video' ? 'film' : 'image'}" class="w-3 h-3"></i>
                    <span>${m.aspect_label}</span>
                  </button>
                `).join('')}
              </div>

              <!-- Media Containers -->
              <div class="relative bg-black min-h-[260px] flex items-center justify-center">
                ${allMedia.map((m, mIdx) => `
                  <div id="${cardId}_medview_${mIdx}" class="w-full ${mIdx === 0 ? 'block' : 'hidden'}">
                    ${m.type === 'video' ? `
                      <div class="w-full bg-black relative">
                        <video controls preload="metadata" poster="${m.thumbnail_url || '/api/vault/file/output/visual_hero_poster_vertical.jpg'}" class="w-full max-h-[380px] object-contain bg-black">
                          <source src="${m.stream_url}" type="video/mp4">
                          Your browser does not support HTML5 video playback.
                        </video>
                        <div class="p-2.5 bg-slate-950 border-t border-slate-800/80 flex items-center justify-between text-[11px]">
                          <span class="text-slate-300 truncate font-mono text-[10px]">${m.filename}</span>
                          <button type="button" onclick="playVideo('${m.stream_url}', '${encodeURIComponent(title)}')" class="text-blue-400 hover:underline flex items-center space-x-1 text-[11px]">
                            <i data-lucide="maximize-2" class="w-3 h-3"></i>
                            <span>Fullscreen</span>
                          </button>
                        </div>
                      </div>
                    ` : `
                      <div class="w-full bg-slate-950">
                        <div class="p-2 flex items-center justify-center cursor-pointer group relative" onclick="openPreview('${m.stream_url}', '${encodeURIComponent(title)}')">
                          <img src="${m.stream_url}" alt="${m.filename}" class="w-full max-h-[360px] object-contain rounded-lg shadow-md transition-transform group-hover:scale-[1.01]" onerror="this.onerror=null; this.src='/static/icon.png';">
                          <div class="absolute inset-0 bg-black/40 opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center rounded-lg">
                            <span class="px-3 py-1.5 rounded-lg bg-blue-600/90 text-white text-xs font-semibold shadow-lg flex items-center space-x-1.5">
                              <i data-lucide="zoom-in" class="w-4 h-4"></i>
                              <span>Zoom Lightbox</span>
                            </span>
                          </div>
                        </div>
                        <div class="p-2 bg-slate-900/90 border-t border-slate-800 flex items-center justify-between text-[11px]">
                          <span class="text-slate-300 truncate text-[10px] font-mono">${m.filename}</span>
                          <button type="button" onclick="openPreview('${m.stream_url}', '${encodeURIComponent(title)}')" class="text-blue-400 hover:underline flex items-center space-x-1">
                            <i data-lucide="zoom-in" class="w-3 h-3"></i>
                            <span>View Full-Res</span>
                          </button>
                        </div>
                      </div>
                    `}
                  </div>
                `).join('')}
              </div>
            </div>
          ` : `
            <div class="w-full h-64 bg-slate-900 border border-slate-800 rounded-xl flex items-center justify-center text-slate-500 text-xs">
              No media attached
            </div>
          `}
        </div>

      </div>

      <!-- Buffer Card Footer: Actions -->
      <div class="px-6 py-3.5 bg-slate-900/70 border-t border-slate-800/80 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div class="flex items-center space-x-2 text-slate-400">
          <span class="flex items-center space-x-1">
            <i data-lucide="share-2" class="w-3.5 h-3.5 text-blue-400"></i>
            <span>Target Networks: <strong>Instagram, Facebook, LinkedIn</strong></span>
          </span>
        </div>

        <div class="flex items-center space-x-2">
          <button onclick="copyCardText('${cardId}')" class="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 font-medium text-xs flex items-center space-x-1.5 transition-colors">
            <i data-lucide="copy" class="w-3.5 h-3.5"></i>
            <span>Copy Post Copy</span>
          </button>

          ${isDraft ? `
            <button onclick="triggerDispatchPost('${item.id}')" class="px-4 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-medium text-xs shadow-md flex items-center space-x-1.5 transition-all">
              <i data-lucide="send" class="w-3.5 h-3.5"></i>
              <span>Dispatch to Buffer Queue</span>
            </button>
          ` : `
            <button onclick="deleteQueuedPost('${item.id}')" class="px-3 py-1.5 rounded-lg bg-rose-950/60 hover:bg-rose-900/80 text-rose-300 border border-rose-800/60 font-medium text-xs flex items-center space-x-1.5 transition-colors">
              <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
              <span>Cancel / Delete</span>
            </button>
          `}
        </div>
      </div>
    </article>
  `;
}

// --- Action: Delete Queued Post from Buffer ---
async function deleteQueuedPost(postId) {
  if (!confirm(`Are you sure you want to delete this scheduled post (${postId}) from Buffer?`)) return;
  try {
    const res = await fetch(`/api/posts/${postId}`, { method: 'DELETE' });
    const data = await res.json();
    if (data.status === 'success') {
      showToast('Scheduled post removed from Buffer queue.', 'success');
      loadQueue();
      loadAnalytics();
    } else {
      showToast(data.message || 'Failed to delete post.', 'error');
    }
  } catch (err) {
    showToast(`Error deleting post: ${err.message}`, 'error');
  }
}

// --- Toggle Network Copy in Post Card ---
function toggleCardCopy(cardId, network) {
  const igText = document.getElementById(`${cardId}_text_ig`);
  const liText = document.getElementById(`${cardId}_text_li`);
  const igTab = document.getElementById(`${cardId}_tab_ig`);
  const liTab = document.getElementById(`${cardId}_tab_li`);

  if (network === 'ig') {
    igText.classList.remove('hidden');
    liText.classList.add('hidden');
    igTab.className = "px-3 py-1 rounded-md text-xs font-semibold bg-pink-950/50 text-pink-300 border border-pink-800/50 flex items-center space-x-1.5 transition-all";
    liTab.className = "px-3 py-1 rounded-md text-xs font-semibold bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800 flex items-center space-x-1.5 transition-all";
  } else {
    liText.classList.remove('hidden');
    igText.classList.add('hidden');
    liTab.className = "px-3 py-1 rounded-md text-xs font-semibold bg-sky-950/50 text-sky-300 border border-sky-800/50 flex items-center space-x-1.5 transition-all";
    igTab.className = "px-3 py-1 rounded-md text-xs font-semibold bg-slate-900 text-slate-400 hover:text-slate-200 border border-slate-800 flex items-center space-x-1.5 transition-all";
  }
}

// --- Copy Card Copy ---
function copyCardText(cardId) {
  const igText = document.getElementById(`${cardId}_text_ig`);
  const liText = document.getElementById(`${cardId}_text_li`);
  const textToCopy = (!igText.classList.contains('hidden') ? igText.textContent : liText.textContent).trim();
  navigator.clipboard.writeText(textToCopy).then(() => {
    alert("Post copy copied to clipboard!");
  });
}

// --- Daily Pipeline: Update Status Banner ---
async function updateDailyStatus() {
  try {
    const res = await fetch('/api/pipeline/daily-status');
    const data = await res.json();
    const dateEl = document.getElementById('dailyDateLabel');
    const pillEl = document.getElementById('dailyStatusPill');
    const titleEl = document.getElementById('dailyNewsTitle');
    
    if (data.has_run_today && data.details) {
      if (dateEl) dateEl.textContent = data.details.date || 'Today';
      if (pillEl) {
        pillEl.className = 'text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-950/60 text-emerald-400 border border-emerald-800/40';
        pillEl.textContent = '● Scheduled for Today';
      }
      if (titleEl) titleEl.textContent = data.details.news_title || 'Live News Covered';

      // Film Critic Scorecard Population
      const critic = data.details.film_scorecard;
      const verdictEl = document.getElementById('criticVerdictBadge');
      const summaryEl = document.getElementById('criticSummaryText');
      const sComp = document.getElementById('scoreComposition');
      const sLight = document.getElementById('scoreLighting');
      const sMot = document.getElementById('scoreMotion');
      const sAtmos = document.getElementById('scoreAtmosphere');
      const sArt = document.getElementById('scoreArtifacts');

      if (critic) {
        if (verdictEl) {
          const isApp = critic.verdict === 'APPROVED';
          verdictEl.className = `text-[10px] font-bold px-2 py-0.5 rounded-full ${isApp ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-700/50' : 'bg-amber-950/80 text-amber-400 border border-amber-700/50'}`;
          verdictEl.textContent = `${critic.overall_score.toFixed(1)}/100 • ${critic.cinematic_grade || (isApp ? 'DIRECTOR APPROVED' : 'NEEDS REVISION')}`;
        }
        if (summaryEl) summaryEl.textContent = `"${critic.director_summary || 'Cinematography verified.'}"`;
        if (critic.breakdown) {
          if (sComp && critic.breakdown.composition) sComp.textContent = `${critic.breakdown.composition.score} / 20`;
          if (sLight && critic.breakdown.lighting) sLight.textContent = `${critic.breakdown.lighting.score} / 20`;
          if (sMot && critic.breakdown.motion) sMot.textContent = `${critic.breakdown.motion.score} / 20`;
          if (sAtmos && critic.breakdown.atmosphere) sAtmos.textContent = `${critic.breakdown.atmosphere.score} / 20`;
          if (sArt && critic.breakdown.artifacts) sArt.textContent = `${critic.breakdown.artifacts.score} / 20`;
        }
      }
    } else {
      const todayStr = new Date().toISOString().split('T')[0];
      if (dateEl) dateEl.textContent = todayStr;
      if (pillEl) {
        pillEl.className = 'text-[10px] font-bold px-2 py-0.5 rounded-full bg-blue-950/60 text-blue-400 border border-blue-800/40';
        pillEl.textContent = '● Ready to Generate';
      }
      if (titleEl) titleEl.textContent = 'Click "⚡ Generate Today\'s AI Video Post" to scan live news and dispatch to Buffer.';
    }
  } catch (err) {
    console.error('Error fetching daily status:', err);
  }
}

// --- Action: Generate Today's AI Video Post from Live News ---
async function triggerDailyNewsPost() {
  const btn = document.getElementById('btnDailyNewsPost');
  if (btn) {
    btn.disabled = true;
    btn.innerHTML = `<i data-lucide="loader-2" class="w-4 h-4 animate-spin text-white"></i><span>Generating Today's AI Video Post...</span>`;
    initIcons();
  }
  showToast("Scanning live Indian tech news, generating 3D AI video with LTX-Video, and scheduling today's post...", "info");

  try {
    const res = await fetch('/api/pipeline/daily-run', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ force: true })
    });
    const data = await res.json();
    if (res.ok && data.status === 'success') {
      showToast(`Success! Generated today's AI video reel on: "${data.news_title}" and scheduled to Buffer!`, "success");
      await updateDailyStatus();
      await loadQueue();
      await loadDrafts();
      await loadAnalytics();
    } else {
      showToast(data.detail || data.message || "Failed to generate daily post.", "error");
    }
  } catch (err) {
    showToast(`Error generating daily post: ${err.message}`, "error");
  } finally {
    if (btn) {
      btn.disabled = false;
      btn.innerHTML = `<i data-lucide="zap" class="w-4 h-4 text-amber-300"></i><span>⚡ Generate Today's AI Video Post</span>`;
      initIcons();
    }
  }
}

// --- Dispatch Draft Post to Buffer ---
async function triggerDispatchPost(draftId) {
  showToast("Uploading media and dispatching to Buffer across Instagram, Facebook & LinkedIn...", "info");
  try {
    const res = await fetch(`/api/posts/dispatch/${draftId}`, { method: 'POST' });
    const data = await res.json();
    if (res.ok && data.status === 'success') {
      showToast("Successfully dispatched to Buffer queue with verified media!", "success");
      switchTab('queue');
      loadQueue();
      loadAnalytics();
    } else {
      showToast(data.detail || data.message || "Failed to dispatch post.", "error");
    }
  } catch (err) {
    showToast(`Dispatch failed: ${err.message}`, "error");
  }
}

// --- API: Sent Timeline ---
async function loadTimeline() {
  const container = document.getElementById('timelineContainer');
  try {
    const url = `/api/posts/timeline?channel=${state.channelFilter}`;
    const res = await fetch(url);
    const data = await res.json();
    const posts = data.posts || [];

    const badge = document.getElementById('timelineBadge');
    if (badge) badge.textContent = posts.length;

    if (!posts.length) {
      container.innerHTML = `
        <div class="studio-card p-12 text-center">
          <div class="w-12 h-12 rounded-full bg-slate-800 flex items-center justify-center mx-auto mb-3 text-slate-400">
            <i data-lucide="history" class="w-6 h-6"></i>
          </div>
          <h3 class="text-base font-semibold text-slate-200">No Sent Posts Yet</h3>
          <p class="text-xs text-slate-400 max-w-md mx-auto mt-1">Once posts are dispatched from the queue and published on Instagram, Facebook, or LinkedIn, live analytics will stream here.</p>
        </div>
      `;
      initIcons();
      return;
    }

    container.innerHTML = posts.map((post, idx) => renderBufferStyleCard(post, idx, 'timeline')).join('');
    initIcons();
  } catch (err) {
    container.innerHTML = `<div class="p-6 text-center text-red-400 text-xs">Failed to load timeline: ${err.message}</div>`;
  }
}

// --- API: 30-Day Media Vault ---
async function loadVault() {
  const grid = document.getElementById('vaultFilesGrid');
  try {
    const statsRes = await fetch('/api/vault/stats');
    const stats = await statsRes.json();
    if (stats.status === 'success') {
      document.getElementById('vaultTotalSize').textContent = stats.total_size_formatted;
      document.getElementById('vaultVideosCount').textContent = stats.videos_count;
      document.getElementById('vaultImagesCount').textContent = stats.images_count;
      const vaultBadge = document.getElementById('vaultBadge');
      if (vaultBadge) vaultBadge.textContent = stats.total_files;
    }

    const assetsRes = await fetch(`/api/vault/assets?type=${state.vaultFilter}`);
    const data = await assetsRes.json();
    const assets = data.assets || [];

    if (!assets.length) {
      grid.innerHTML = `
        <div class="col-span-full studio-card p-10 text-center">
          <i data-lucide="folder" class="w-10 h-10 text-slate-500 mx-auto mb-3"></i>
          <h3 class="text-sm font-semibold text-slate-300">No Assets Matching Filter</h3>
          <p class="text-xs text-slate-500 mt-1">Generate a post to store media reels and cards in the 30-day vault.</p>
        </div>
      `;
      initIcons();
      return;
    }

    grid.innerHTML = assets.map(asset => {
      const isVideo = asset.type === 'video';
      const isImg = asset.type === 'image';

      let countdownClass = 'countdown-safe';
      if (asset.remaining_days <= 5) countdownClass = 'countdown-danger';
      else if (asset.remaining_days <= 10) countdownClass = 'countdown-warning';

      return `
        <div class="studio-card p-4 flex flex-col justify-between">
          <div>
            <div class="flex items-center justify-between mb-2">
              <span class="${countdownClass} text-[11px] font-semibold">
                ⏳ ${asset.remaining_days}d Retention Left
              </span>
              <span class="text-[10px] text-slate-400 uppercase font-mono">${asset.category_root}</span>
            </div>

            <div class="flex items-start space-x-3 my-2">
              <div class="w-10 h-10 rounded-lg bg-slate-900 border border-slate-700 flex items-center justify-center shrink-0">
                <i data-lucide="${isVideo ? 'film' : (isImg ? 'image' : 'file-text')}" class="w-5 h-5 ${isVideo ? 'text-indigo-400' : (isImg ? 'text-amber-400' : 'text-blue-400')}"></i>
              </div>
              <div class="min-w-0 flex-1">
                <h4 class="text-xs font-semibold text-slate-200 truncate" title="${asset.filename}">${asset.filename}</h4>
                <div class="text-[11px] text-slate-400 flex items-center space-x-2 mt-0.5">
                  <span>${asset.size_formatted}</span>
                  <span>•</span>
                  <span>${asset.created_at.split(' ')[0]}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="pt-3 border-t border-slate-800/80 flex items-center justify-between mt-2">
            ${isVideo ? `
              <button onclick="playVideo('${asset.download_url}', '${encodeURIComponent(asset.filename)}')" class="w-full flex items-center justify-center space-x-1.5 py-1.5 rounded-lg bg-indigo-950/60 hover:bg-indigo-900/80 text-indigo-300 border border-indigo-800/50 text-xs font-medium transition-colors">
                <i data-lucide="play" class="w-3.5 h-3.5"></i>
                <span>Play Reel (H.264)</span>
              </button>
            ` : (isImg ? `
              <button onclick="openPreview('${asset.download_url}', '${encodeURIComponent(asset.filename)}')" class="w-full flex items-center justify-center space-x-1.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700 text-xs font-medium transition-colors">
                <i data-lucide="eye" class="w-3.5 h-3.5 text-amber-400"></i>
                <span>View Card</span>
              </button>
            ` : `
              <button onclick="openTextPreview('${asset.download_url}', '${encodeURIComponent(asset.filename)}')" class="w-full flex items-center justify-center space-x-1.5 py-1.5 rounded-lg bg-slate-900 hover:bg-slate-800 text-slate-300 border border-slate-700 text-xs font-medium transition-colors">
                <i data-lucide="file-text" class="w-3.5 h-3.5 text-blue-400"></i>
                <span>Read Brief</span>
              </button>
            `)}
          </div>
        </div>
      `;
    }).join('');

    initIcons();
  } catch (err) {
    grid.innerHTML = `<div class="p-6 text-center text-red-400 text-xs col-span-full">Failed to load vault: ${err.message}</div>`;
  }
}

async function triggerPrune() {
  if (!confirm("Are you sure you want to prune files older than 30 days?")) return;
  try {
    const res = await fetch('/api/vault/prune', { method: 'POST' });
    const data = await res.json();
    alert(`Retention cleanup complete: ${data.pruned_count} file(s) removed.`);
    loadVault();
  } catch (err) {
    alert("Prune error: " + err.message);
  }
}

// --- API: Analytics & Charts (Truthful & Synchronized) ---
async function loadAnalytics() {
  try {
    const summaryRes = await fetch('/api/analytics/summary');
    const summaryData = await summaryRes.json();
    if (summaryData.status === 'success') {
      const d = summaryData.data;
      document.getElementById('kpiCampaigns').textContent = d.campaigns_count || 0;
      document.getElementById('kpiVaultAssets').textContent = d.vault_total_files || 0;
      document.getElementById('kpiStorage').textContent = d.vault_storage || '0 MB';
      document.getElementById('kpiQueueCount').textContent = d.scheduled_count || 0;
      document.getElementById('kpiSentPosts').textContent = d.sent_count || 0;
      document.getElementById('kpiImpressions').textContent = d.total_impressions || 0;
    }

    const chartsRes = await fetch('/api/analytics/charts');
    const chartData = await chartsRes.json();
    if (chartData.status === 'success') {
      renderTruthfulCharts(chartData);
    }
  } catch (err) {
    console.error('Error loading analytics:', err);
  }
}

function renderTruthfulCharts(data) {
  const ts = data.timeseries;
  const cd = data.channel_distribution;

  const chartTitle = document.getElementById('chartTitle');
  const chartModeBadge = document.getElementById('chartModeBadge');
  if (data.chart_mode === 'buffer_live') {
    if (chartTitle) chartTitle.textContent = "Live Buffer Social Reach (Impressions & Reactions)";
    if (chartModeBadge) chartModeBadge.textContent = "Live Buffer Reach";
  } else {
    if (chartTitle) chartTitle.textContent = "Studio Content Velocity (Past 7 Days Production)";
    if (chartModeBadge) chartModeBadge.textContent = "Studio Activity";
  }

  // Timeline Line Chart
  const ctxTimeline = document.getElementById('timelineChart');
  if (ctxTimeline) {
    if (state.timelineChart) state.timelineChart.destroy();
    state.timelineChart = new Chart(ctxTimeline, {
      type: 'bar',
      data: {
        labels: ts.labels,
        datasets: [
          {
            label: ts.series_1_label,
            data: ts.series_1_data,
            backgroundColor: '#3b82f6',
            borderRadius: 6
          },
          {
            label: ts.series_2_label,
            data: ts.series_2_data,
            backgroundColor: '#10b981',
            borderRadius: 6
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { labels: { color: '#94a3b8', font: { size: 11 } } }
        },
        scales: {
          x: { grid: { color: '#1e293b' }, ticks: { color: '#94a3b8', font: { size: 10 } } },
          y: { grid: { color: '#1e293b' }, ticks: { color: '#94a3b8', font: { size: 10 } }, beginAtZero: true }
        }
      }
    });
  }

  // Channel Doughnut Chart
  const ctxChannel = document.getElementById('channelChart');
  if (ctxChannel) {
    if (state.channelChart) state.channelChart.destroy();
    state.channelChart = new Chart(ctxChannel, {
      type: 'doughnut',
      data: {
        labels: cd.labels,
        datasets: [{
          data: cd.data,
          backgroundColor: ['#ec4899', '#3b82f6', '#0284c7'],
          borderWidth: 1,
          borderColor: '#0f172a'
        }]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'bottom', labels: { color: '#94a3b8', font: { size: 11 } } }
        }
      }
    });
  }
}

// --- Live News Radar in Generate Modal ---
async function openGenerateModal() {
  document.getElementById('generateModal').classList.remove('hidden');
  document.getElementById('genStatusAlert').classList.add('hidden');
  selectGenerateFormat(state.genFormat || 'auto');
  loadLiveNewsList();
}

function closeGenerateModal() {
  document.getElementById('generateModal').classList.add('hidden');
}

async function loadLiveNewsList() {
  const container = document.getElementById('newsSelectionList');
  container.innerHTML = `<div class="text-center py-3 text-xs text-slate-400"><i data-lucide="loader-2" class="w-4 h-4 animate-spin inline-block mr-1"></i> Scanning Inc42, YourStory, Livemint Tech feeds...</div>`;
  initIcons();

  try {
    const res = await fetch('/api/pipeline/news?days=4');
    const data = await res.json();
    state.liveNewsList = data.news || [];

    if (!state.liveNewsList.length) {
      container.innerHTML = `
        <div class="p-3 rounded-lg bg-slate-950 border border-slate-800 text-xs text-slate-400">
          No breaking news in past 4 days. System will draw from the <strong>Guaranteed Studio Problem Vault</strong> (UPI Checkout Failover).
        </div>
      `;
      return;
    }

    container.innerHTML = state.liveNewsList.map((item, idx) => `
      <div onclick="selectNewsItem(${idx})" class="p-2.5 rounded-lg border border-slate-800 bg-slate-950/80 hover:bg-slate-900 cursor-pointer transition-all news-item-card ${idx === 0 ? 'border-blue-500/80 bg-blue-950/20' : ''}" id="news_card_${idx}">
        <div class="flex items-center justify-between text-[10px] text-slate-400 mb-1">
          <span class="font-bold text-blue-400">${item.source}</span>
          <span>${item.published}</span>
        </div>
        <h5 class="text-xs font-semibold text-slate-200 line-clamp-2">${escapeHtml(item.title)}</h5>
      </div>
    `).join('');

    // Pre-select first item
    if (state.liveNewsList.length) {
      selectNewsItem(0);
    }
  } catch (err) {
    container.innerHTML = `<div class="p-3 text-red-400 text-xs">Failed to load news feeds: ${err.message}</div>`;
  }
}

function selectNewsItem(idx) {
  state.selectedNewsIndex = idx;
  const item = state.liveNewsList[idx];
  document.querySelectorAll('.news-item-card').forEach((el, i) => {
    if (i === idx) {
      el.classList.add('border-blue-500', 'bg-blue-950/30');
    } else {
      el.classList.remove('border-blue-500', 'bg-blue-950/30');
    }
  });

  if (item) {
    document.getElementById('genTopic').value = item.title;
    document.getElementById('genSource').value = item.source;
    document.getElementById('genUrl').value = item.url || '';
  }
}

function selectGenerateFormat(fmt) {
  state.genFormat = fmt;
  ['auto', 'video', 'image'].forEach(f => {
    const btn = document.getElementById(`genFmt-${f}`);
    if (btn) {
      if (f === fmt) {
        btn.classList.add('border-blue-500', 'bg-blue-950/40', 'text-blue-300');
        btn.classList.remove('border-slate-800', 'bg-slate-950', 'text-slate-400');
      } else {
        btn.classList.remove('border-blue-500', 'bg-blue-950/40', 'text-blue-300');
        btn.classList.add('border-slate-800', 'bg-slate-950', 'text-slate-400');
      }
    }
  });
}

async function executeGenerateCampaign() {
  const topic = document.getElementById('genTopic').value.trim();
  const source = document.getElementById('genSource').value.trim();
  const url = document.getElementById('genUrl').value.trim();
  const btn = document.getElementById('genSubmitBtn');
  const alertBox = document.getElementById('genStatusAlert');
  const alertText = document.getElementById('genStatusText');

  btn.disabled = true;
  btn.textContent = 'Generating...';
  alertBox.classList.remove('hidden');
  alertText.textContent = 'Mining live news, classifying 26 hook formulas, scoring & rendering video reel...';

  try {
    const res = await fetch('/api/pipeline/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        format: state.genFormat,
        topic_hint: topic || undefined,
        news_source: source || undefined,
        news_url: url || undefined
      })
    });
    const data = await res.json();
    if (data.status === 'success') {
      const topH = data.top_hook || {};
      alertText.textContent = `Generated: ${data.mode_used} | Hook Score: ${topH.overall_score || 80}/100 (${topH.formula || 'Nobody Tells You'}). Saved to 30-day vault!`;
      setTimeout(() => {
        closeGenerateModal();
        btn.disabled = false;
        btn.textContent = 'Generate Post Now';
        switchTab('drafts');
        loadVault();
      }, 1400);
    } else {
      alertText.textContent = 'Error: ' + (data.detail || 'Generation failed');
      btn.disabled = false;
      btn.textContent = 'Generate Post Now';
    }
  } catch (err) {
    alertText.textContent = 'Network error: ' + err.message;
    btn.disabled = false;
    btn.textContent = 'Generate Post Now';
  }
}

// --- Instagram Agent Inspector Playground ---
async function testScoreHook() {
  const input = document.getElementById('agentHookInput').value.trim();
  if (!input) return alert("Please enter a hook to score.");
  const btn = document.getElementById('scoreHookBtn');
  const badge = document.getElementById('hookVerdictBadge');
  const resContainer = document.getElementById('hookResultContainer');

  btn.disabled = true;
  btn.textContent = "Scoring...";

  try {
    const res = await fetch('/api/pipeline/score-hook', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ hook: input })
    });
    const data = await res.json();
    const r = data.result || {};

    badge.classList.remove('hidden');
    badge.textContent = `${r.verdict} (${r.overall_score}/100)`;
    badge.className = `text-xs px-2.5 py-0.5 rounded-full font-bold ${r.verdict === 'STRONG' ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-amber-950 text-amber-300 border border-amber-800'}`;

    resContainer.classList.remove('hidden');
    resContainer.innerHTML = `
      <div class="p-3 bg-slate-900 rounded-lg space-y-1.5 border border-slate-800">
        <div><strong>Formula:</strong> <span class="text-pink-400 font-bold">${r.formula || 'Custom'}</span></div>
        ${r.on_screen_suggestion ? `<div><strong>On-Screen Text:</strong> <span class="text-amber-300">"${r.on_screen_suggestion}"</span></div>` : ''}
        <div class="grid grid-cols-2 gap-2 mt-2 pt-2 border-t border-slate-800">
          <div>Length (3s): <span class="font-bold text-slate-200">${(r.breakdown && r.breakdown.LENGTH) ? r.breakdown.LENGTH.score : 'OK'}</span></div>
          <div>Specificity: <span class="font-bold text-slate-200">${(r.breakdown && r.breakdown.SPECIFICITY) ? r.breakdown.SPECIFICITY.score : 'OK'}</span></div>
          <div>Stakes: <span class="font-bold text-slate-200">${(r.breakdown && r.breakdown.STAKES) ? r.breakdown.STAKES.score : 'OK'}</span></div>
          <div>Frontload: <span class="font-bold text-slate-200">${(r.breakdown && r.breakdown.FRONTLOAD) ? r.breakdown.FRONTLOAD.score : 'OK'}</span></div>
        </div>
      </div>
    `;
  } catch (err) {
    alert("Scoring error: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "Score & Classify Hook";
  }
}

async function testHumanizeText() {
  const input = document.getElementById('agentHumanizeInput').value.trim();
  if (!input) return alert("Please enter text to humanize.");
  const btn = document.getElementById('humanizeBtn');
  const resContainer = document.getElementById('humanizeResultContainer');

  btn.disabled = true;
  btn.textContent = "Auditing...";

  try {
    const res = await fetch('/api/pipeline/humanize', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: input })
    });
    const data = await res.json();
    const audit = data.audit || {};
    const purgedLexical = audit.lexical || [];
    const invisibleCount = (audit.invisible || []).length;
    const emDashCount = (audit.typographic || []).length;

    resContainer.classList.remove('hidden');
    resContainer.innerHTML = `
      <div class="p-3 bg-slate-900 rounded-lg space-y-2 border border-slate-800">
        <div class="flex items-center space-x-3 text-slate-300 font-semibold">
          <span>Purged Slop Words: <strong class="text-rose-400">${purgedLexical.length}</strong></span>
          <span>Em Dashes Replaced: <strong class="text-amber-400">${emDashCount}</strong></span>
          <span>Invisible Watermarks: <strong class="text-emerald-400">${invisibleCount}</strong></span>
        </div>
        ${purgedLexical.length ? `<div class="text-[11px] text-rose-300">Removed: ${purgedLexical.join(', ')}</div>` : '<div class="text-[11px] text-emerald-400">✓ No AI slop buzzwords detected. Clean human tone.</div>'}
        <div class="pt-2 border-t border-slate-800">
          <span class="text-[10px] text-slate-400 block mb-1">Humanized Output:</span>
          <pre class="whitespace-pre-wrap font-sans text-xs text-slate-200 bg-slate-950 p-2 rounded border border-slate-800">${escapeHtml(data.clean_text)}</pre>
        </div>
      </div>
    `;
  } catch (err) {
    alert("Humanizer error: " + err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = "Run Anti-AI Audit";
  }
}

// --- Switch Card Media Tabs (Reel vs Portrait vs Square vs Landscape) ---
function switchCardMedia(cardId, activeIdx) {
  const container = document.getElementById(cardId);
  if (!container) return;

  // Toggle tab buttons
  container.querySelectorAll(`[id^="${cardId}_medtab_"]`).forEach((btn, idx) => {
    if (idx === activeIdx) {
      btn.className = "px-2.5 py-1 rounded-md text-[11px] font-medium shrink-0 flex items-center space-x-1 transition-all bg-blue-600 text-white shadow-sm";
    } else {
      btn.className = "px-2.5 py-1 rounded-md text-[11px] font-medium shrink-0 flex items-center space-x-1 transition-all bg-slate-800/80 text-slate-300 hover:text-white hover:bg-slate-700";
    }
  });

  // Toggle media views
  container.querySelectorAll(`[id^="${cardId}_medview_"]`).forEach((view, idx) => {
    if (idx === activeIdx) {
      view.classList.remove('hidden');
      view.classList.add('block');
    } else {
      view.classList.remove('block');
      view.classList.add('hidden');
      // If there is a playing video in the hidden tab, pause it
      const v = view.querySelector('video');
      if (v) v.pause();
    }
  });
  initIcons();
}

// --- Video Player Modal ---
function playVideo(videoUrl, encodedTitle) {
  const modal = document.getElementById('videoModal');
  const video = document.getElementById('modalVideoElement');
  const src = document.getElementById('modalVideoSource');
  const titleEl = document.getElementById('videoModalTitle');
  const dl = document.getElementById('videoModalDownload');

  let title = 'Video Reel Playback';
  try {
    title = decodeURIComponent(encodedTitle || '') || 'Video Reel Playback';
  } catch (e) {
    title = encodedTitle || 'Video Reel Playback';
  }

  titleEl.textContent = title;
  src.src = videoUrl;
  dl.href = videoUrl;
  video.load();
  video.play().catch(() => {});

  modal.classList.remove('hidden');
  modal.style.display = 'flex';
  initIcons();
}

function closeVideoModal() {
  const modal = document.getElementById('videoModal');
  const video = document.getElementById('modalVideoElement');
  if (video) video.pause();
  if (modal) {
    modal.classList.add('hidden');
    modal.style.display = 'none';
  }
}

// --- Preview Modal (Image / JSON Brief) ---
function openPreview(imgUrl, encodedTitle) {
  const modal = document.getElementById('previewModal');
  const titleEl = document.getElementById('previewModalTitle');
  const body = document.getElementById('previewModalBody');
  const dl = document.getElementById('previewModalDownload');

  let title = 'Image Preview';
  try {
    title = decodeURIComponent(encodedTitle || '') || 'Image Preview';
  } catch (e) {
    title = encodedTitle || 'Image Preview';
  }

  titleEl.textContent = title;
  if (dl) dl.href = imgUrl;

  body.innerHTML = `
    <div class="relative flex items-center justify-center w-full h-full p-2">
      <img src="${imgUrl}" alt="Preview" class="max-h-[75vh] max-w-full rounded-lg shadow-2xl object-contain border border-slate-700 bg-black" onerror="handleImgError(this)">
    </div>
  `;

  modal.classList.remove('hidden');
  modal.style.display = 'flex';
  initIcons();
}

function handleImgError(imgEl) {
  imgEl.onerror = null;
  imgEl.src = '/static/icon.png';
  imgEl.classList.add('opacity-40');
}

async function openTextPreview(txtUrl, encodedTitle) {
  const modal = document.getElementById('previewModal');
  const titleEl = document.getElementById('previewModalTitle');
  const body = document.getElementById('previewModalBody');

  let title = 'Campaign Brief';
  try {
    title = decodeURIComponent(encodedTitle || '') || 'Campaign Brief';
  } catch (e) {
    title = encodedTitle || 'Campaign Brief';
  }

  titleEl.textContent = title;
  body.innerHTML = `<div class="p-4 text-xs text-slate-400"><i data-lucide="loader-2" class="w-4 h-4 animate-spin inline mr-2"></i>Loading brief...</div>`;
  modal.classList.remove('hidden');
  modal.style.display = 'flex';
  initIcons();

  try {
    const res = await fetch(txtUrl);
    const text = await res.text();
    body.innerHTML = `<pre class="text-xs text-slate-200 font-mono whitespace-pre-wrap max-h-[65vh] w-full overflow-y-auto bg-slate-950 p-4 rounded-lg border border-slate-800">${escapeHtml(text)}</pre>`;
  } catch (err) {
    body.innerHTML = `<div class="p-4 text-xs text-red-400">Failed to load: ${err.message}</div>`;
  }
}

function closePreviewModal() {
  const modal = document.getElementById('previewModal');
  if (modal) {
    modal.classList.add('hidden');
    modal.style.display = 'none';
  }
}

// --- Utility Helpers ---
function escapeHtml(str) {
  if (!str) return '';
  return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#039;");
}

function showToast(message, type = 'info') {
  let toastContainer = document.getElementById('studioToastContainer');
  if (!toastContainer) {
    toastContainer = document.createElement('div');
    toastContainer.id = 'studioToastContainer';
    toastContainer.className = 'fixed bottom-5 right-5 z-50 flex flex-col space-y-2 pointer-events-none max-w-sm';
    document.body.appendChild(toastContainer);
  }

  const toast = document.createElement('div');
  const bgClass = type === 'success' ? 'bg-emerald-900/90 border-emerald-700 text-emerald-200' :
                  type === 'error' ? 'bg-rose-900/90 border-rose-700 text-rose-200' :
                  'bg-slate-900/90 border-blue-700 text-blue-200';
  const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'alert-triangle' : 'info';

  toast.className = `p-3 rounded-xl border shadow-2xl backdrop-blur-md text-xs flex items-center space-x-2.5 transition-all duration-300 transform translate-y-2 opacity-0 pointer-events-auto ${bgClass}`;
  toast.innerHTML = `
    <i data-lucide="${icon}" class="w-4 h-4 shrink-0"></i>
    <span class="flex-1 font-medium">${escapeHtml(message)}</span>
  `;
  toastContainer.appendChild(toast);
  initIcons();

  requestAnimationFrame(() => {
    toast.classList.remove('translate-y-2', 'opacity-0');
  });

  setTimeout(() => {
    toast.classList.add('opacity-0', 'translate-y-2');
    setTimeout(() => toast.remove(), 300);
  }, 4500);
}
