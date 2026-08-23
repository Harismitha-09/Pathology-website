/**
 * ApexPath Diagnostics - Core Application Logic & AI Assistant Client
 * Connects frontend views to Flask REST API & OpenRouter RAG Engine.
 */

let cachedTests = [];
let cachedPackages = [];
let currentCategory = "All";
let chatConversationHistory = [];

// 1. INITIALIZE & FETCH CATALOG FROM FLASK API
async function loadCatalogAndPackages() {
    try {
        const [testsRes, pkgRes] = await Promise.all([
            fetch('/api/tests'),
            fetch('/api/packages')
        ]);
        const testsJson = await testsRes.json();
        const pkgJson = await pkgRes.json();

        if (testsJson.status === 'success') {
            cachedTests = testsJson.data;
            renderCatalog(cachedTests);
            renderTestCheckboxList(cachedTests);
        }

        if (pkgJson.status === 'success') {
            cachedPackages = pkgJson.data;
            renderFeaturedPackages(cachedPackages);
        }
    } catch (err) {
        console.error("API error loading catalog:", err);
    }
}

// 2. NAVIGATION / TAB SWITCHING
function switchTab(tabId) {
    document.querySelectorAll(".view-section").forEach(sec => sec.classList.remove("active"));
    const targetSection = document.getElementById(`view-${tabId}`);
    if (targetSection) {
        targetSection.classList.add("active");
    }

    document.querySelectorAll(".nav-link").forEach(link => {
        link.classList.remove("active");
        if (link.getAttribute("href") === `#${tabId}`) {
            link.classList.add("active");
        }
    });

    window.scrollTo({ top: 0, behavior: "smooth" });

    if (tabId === "portal") {
        fetchAndRenderWorklist();
    } else if (tabId === "ai") {
        loadAIStatusAndDocs();
    }
}

// 3. RENDER FEATURED PACKAGES
function renderFeaturedPackages(packages) {
    const container = document.getElementById("featuredPackagesList");
    if (!container) return;

    container.innerHTML = packages.map(pkg => `
        <div class="package-card ${pkg.highlight ? 'highlight' : ''}">
            ${pkg.highlight ? '<div class="pkg-ribbon">Recommended</div>' : ''}
            <div>
                <div class="pkg-header">
                    <span class="pkg-category">${pkg.category}</span>
                    <h3>${pkg.title}</h3>
                </div>
                <div class="pkg-price-row">
                    <span class="pkg-price">$${pkg.price.toFixed(2)}</span>
                    <span class="pkg-original-price">$${pkg.originalPrice.toFixed(2)}</span>
                    <span class="pkg-discount">${pkg.discount}</span>
                </div>
                <ul class="pkg-features">
                    ${pkg.features.map(f => `<li><i class="fa-solid fa-circle-check"></i> ${f}</li>`).join('')}
                </ul>
            </div>
            <button class="btn btn-primary btn-block" onclick="bookPackageDirect('${pkg.id}')">
                <i class="fa-solid fa-cart-plus"></i> Select Package
            </button>
        </div>
    `).join("");
}

// 4. RENDER TEST CATALOG & FILTERS
function renderCatalog(testsToRender) {
    const grid = document.getElementById("testsGrid");
    if (!grid) return;

    if (!testsToRender || testsToRender.length === 0) {
        grid.innerHTML = `<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted);">
            <i class="fa-solid fa-flask fa-3x" style="margin-bottom: 12px; color: #cbd5e1;"></i>
            <h3>No diagnostic tests found</h3>
            <p>Try searching for other parameters like 'CBC', 'Thyroid', or 'Glucose'</p>
        </div>`;
        return;
    }

    grid.innerHTML = testsToRender.map(test => `
        <div class="test-card">
            <div>
                <span class="test-meta-badge bg-blue">${test.category}</span>
                <h4>${test.name}</h4>
                <p>${test.description}</p>
                <div style="font-size: 0.8rem; color: var(--text-muted); margin-bottom: 12px;">
                    <div><i class="fa-solid fa-clock" style="color: var(--primary-color);"></i> Results in: <strong>${test.tat}</strong></div>
                    <div><i class="fa-solid fa-utensils" style="color: var(--primary-color);"></i> ${test.fasting}</div>
                </div>
            </div>
            <div class="test-card-footer">
                <div>
                    <span class="test-price">$${test.price.toFixed(2)}</span>
                    <span style="font-size: 0.8rem; text-decoration: line-through; color: var(--text-light); margin-left: 6px;">$${test.originalPrice.toFixed(2)}</span>
                </div>
                <button class="btn btn-outline btn-sm" onclick="selectTestAndGoToBooking('${test.id}')">
                    <i class="fa-solid fa-plus"></i> Add to Booking
                </button>
            </div>
        </div>
    `).join("");
}

function filterCategory(category) {
    currentCategory = category;
    document.querySelectorAll(".cat-pill").forEach(pill => {
        pill.classList.toggle("active", pill.innerText.trim() === category || (category === "All" && pill.innerText.trim() === "All Tests"));
    });
    filterTests();
}

function filterTests() {
    const query = (document.getElementById("testSearchInput")?.value || "").toLowerCase().trim();
    let filtered = cachedTests;

    if (currentCategory !== "All") {
        filtered = filtered.filter(t => t.category.toLowerCase().includes(currentCategory.toLowerCase()));
    }

    if (query) {
        filtered = filtered.filter(t =>
            t.name.toLowerCase().includes(query) ||
            t.description.toLowerCase().includes(query) ||
            t.category.toLowerCase().includes(query)
        );
    }

    renderCatalog(filtered);
}

// 5. BOOKING FORM DYNAMICS & SUBMIT TO FLASK API
function renderTestCheckboxList(tests) {
    const container = document.getElementById("testCheckboxList");
    if (!container) return;

    container.innerHTML = tests.map(test => `
        <div class="test-item-row">
            <label for="chk-${test.id}">
                <input type="checkbox" id="chk-${test.id}" value="${test.id}" data-price="${test.price}" data-name="${test.name}" onchange="updateBookingSummary()">
                <span>${test.name}</span>
            </label>
            <span style="font-weight: 700; font-size: 0.9rem; color: var(--secondary-color);">$${test.price.toFixed(2)}</span>
        </div>
    `).join("");
}

function updateBookingSummary() {
    const checkboxes = document.querySelectorAll("#testCheckboxList input[type='checkbox']:checked");
    const previewList = document.getElementById("selectedTestsPreview");
    const subtotalElem = document.getElementById("summarySubtotal");
    const totalElem = document.getElementById("summaryTotal");

    if (checkboxes.length === 0) {
        previewList.innerHTML = `<p class="text-muted">No tests selected yet. Please check tests from the list.</p>`;
        subtotalElem.innerText = "$0.00";
        totalElem.innerText = "$0.00";
        return;
    }

    let subtotal = 0;
    let itemsHtml = "";

    checkboxes.forEach(chk => {
        const name = chk.dataset.name;
        const price = parseFloat(chk.dataset.price);
        subtotal += price;
        itemsHtml += `
            <div class="summary-test-item">
                <span>${name}</span>
                <strong>$${price.toFixed(2)}</strong>
            </div>
        `;
    });

    previewList.innerHTML = itemsHtml;
    subtotalElem.innerText = `$${subtotal.toFixed(2)}`;
    totalElem.innerText = `$${subtotal.toFixed(2)}`;
}

function selectTestAndGoToBooking(testId) {
    switchTab("booking");
    setTimeout(() => {
        const chk = document.getElementById(`chk-${testId}`);
        if (chk) {
            chk.checked = true;
            updateBookingSummary();
        }
    }, 100);
}

function bookPackageDirect(pkgId) {
    const pkg = cachedPackages.find(p => p.id === pkgId);
    if (!pkg) return;

    switchTab("booking");
    setTimeout(() => {
        document.querySelectorAll("#testCheckboxList input[type='checkbox']").forEach(c => c.checked = false);
        pkg.testIds.forEach(tId => {
            const chk = document.getElementById(`chk-${tId}`);
            if (chk) chk.checked = true;
        });
        updateBookingSummary();
    }, 100);
}

function toggleAddressField(isHome) {
    const addressGroup = document.getElementById("addressGroup");
    const addressInput = document.getElementById("pAddress");
    if (addressGroup && addressInput) {
        if (isHome) {
            addressGroup.style.display = "flex";
            addressInput.required = true;
        } else {
            addressGroup.style.display = "none";
            addressInput.required = false;
        }
    }
}

async function handleBookingSubmit(e) {
    e.preventDefault();

    const selectedCheckboxes = document.querySelectorAll("#testCheckboxList input[type='checkbox']:checked");
    if (selectedCheckboxes.length === 0) {
        alert("Please select at least one diagnostic test to proceed.");
        return;
    }

    const testIds = Array.from(selectedCheckboxes).map(c => c.value);
    const patientName = document.getElementById("pName").value.trim();
    const age = parseInt(document.getElementById("pAge").value);
    const gender = document.getElementById("pGender").value;
    const phone = document.getElementById("pPhone").value.trim();
    const email = document.getElementById("pEmail").value.trim();
    const collectionType = document.querySelector("input[name='collectionType']:checked").value;
    const address = collectionType === "Home Collection" ? document.getElementById("pAddress").value.trim() : "Main Laboratory Clinic";
    const date = document.getElementById("bDate").value;
    const slot = document.getElementById("bSlot").value;
    const doctor = document.getElementById("referDoctor").value.trim() || "Self Referral";

    const payload = {
        patientName,
        age,
        gender,
        phone,
        email,
        collectionType,
        address,
        date,
        slot,
        doctor,
        testIds
    };

    try {
        const res = await fetch('/api/bookings', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const json = await res.json();
        if (json.status === 'success') {
            document.getElementById("appointmentForm").reset();
            updateBookingSummary();
            showToast(`Appointment confirmed! Your Tracking ID is ${json.bookingId}`);
            
            switchTab("tracking");
            document.getElementById("trackInput").value = json.bookingId;
            trackSample();
        } else {
            alert(json.message || "Failed to create booking.");
        }
    } catch (err) {
        console.error("Booking error:", err);
        alert("Server error processing your booking. Please ensure Flask server is running.");
    }
}

// 6. LIVE SAMPLE TRACKER (FLASK API)
async function trackSample() {
    const inputVal = (document.getElementById("trackInput").value || "").trim().toUpperCase();
    if (!inputVal) {
        alert("Please enter a valid Booking ID (e.g., APX-9101).");
        return;
    }

    try {
        const res = await fetch(`/api/track/${inputVal}`);
        const json = await res.json();

        const resultBox = document.getElementById("trackingResultBox");
        if (json.status !== 'success') {
            resultBox.style.display = "none";
            alert(`No record found for Booking ID: ${inputVal}. Please check and retry.`);
            return;
        }

        const found = json.data;
        resultBox.style.display = "block";

        document.getElementById("trackPatientName").innerText = `Patient: ${found.patientName} (${found.age}y / ${found.gender})`;
        document.getElementById("trackDetails").innerText = `Tests: ${found.tests.join(", ")} | Collection: ${found.collectionType} (${found.slot})`;
        document.getElementById("trackBarcodeText").innerText = found.bookingId;

        const badge = document.getElementById("trackStatusBadge");
        badge.innerText = found.statusText;
        badge.className = "badge-status";
        if (found.statusStep >= 6) {
            badge.classList.add("ready");
        } else if (found.statusStep >= 3) {
            badge.classList.add("processing");
        } else {
            badge.classList.add("collected");
        }

        for (let i = 1; i <= 6; i++) {
            const stepNode = document.getElementById(`step-${i}`);
            if (!stepNode) continue;
            stepNode.classList.remove("completed", "active");
            if (i < found.statusStep) {
                stepNode.classList.add("completed");
            } else if (i === found.statusStep) {
                stepNode.classList.add("active");
            }
        }

        for (let j = 1; j <= 5; j++) {
            const conn = document.getElementById(`conn-${j}`);
            if (!conn) continue;
            conn.classList.remove("completed");
            if (j < found.statusStep) {
                conn.classList.add("completed");
            }
        }

        const footerAction = document.getElementById("trackFooterAction");
        if (found.statusStep >= 6) {
            footerAction.innerHTML = `
                <button class="btn btn-primary btn-lg" onclick="openReportForBooking('${found.bookingId}')">
                    <i class="fa-solid fa-file-pdf"></i> View & Download Official e-Report
                </button>
            `;
        } else {
            footerAction.innerHTML = `
                <p class="text-muted"><i class="fa-solid fa-spinner fa-spin"></i> Testing in progress. Estimated completion within standard turnaround time.</p>
            `;
        }
    } catch (err) {
        console.error("Tracking fetch error:", err);
    }
}

function quickTrack(id) {
    document.getElementById("trackInput").value = id;
    trackSample();
}

// 7. DIGITAL REPORT VIEWER (FLASK API)
function openReportForBooking(bookingId) {
    switchTab("reports");
    document.getElementById("reportLookupId").value = bookingId;
    loadOfficialReport();
}

async function loadOfficialReport() {
    const id = (document.getElementById("reportLookupId").value || "").trim().toUpperCase();
    if (!id) return;

    try {
        const res = await fetch(`/api/reports/${id}`);
        const json = await res.json();

        if (json.status !== 'success') {
            alert(`Report not found for ID: ${id}`);
            return;
        }

        const found = json.data;
        if (found.statusStep < 6) {
            alert(`Sample status is currently "${found.statusText}". Report verification will be available once authorized by the MD Pathologist.`);
            return;
        }

        document.getElementById("repPatientName").innerText = found.patientName;
        document.getElementById("repAgeGender").innerText = `${found.age} Yrs / ${found.gender}`;
        document.getElementById("repBookingId").innerText = found.bookingId;
        document.getElementById("repDoctor").innerText = found.doctor || "Self";
        document.getElementById("repCollectionDate").innerText = found.collectionDate;
        document.getElementById("repAuthDate").innerText = `${found.collectionDate.split(' ')[0]} (Certified)`;
        document.getElementById("repTestTitle").innerText = found.tests.join(" + ").toUpperCase();
        document.getElementById("repNotes").innerText = found.notes || "Parameters evaluated using automated photometric and flow cytometry analyzers. Clinically correlated.";
        if (document.getElementById("repDocSignName")) {
            document.getElementById("repDocSignName").innerText = found.verifiedBy || "Dr. Marcus Vance, MD, FRCPath";
        }

        const tbody = document.getElementById("reportBodyParams");
        if (found.parameters && found.parameters.length > 0) {
            tbody.innerHTML = found.parameters.map(param => `
                <tr>
                    <td><strong>${param.parameter_name}</strong></td>
                    <td><strong style="color: ${param.flag_status === 'Normal' ? '#0f172a' : '#e11d48'};">${param.observed_value}</strong></td>
                    <td>${param.unit || '-'}</td>
                    <td>${param.min_range} - ${param.max_range}</td>
                    <td><span class="flag-badge flag-${param.flag_status.toLowerCase()}">${param.flag_status}</span></td>
                </tr>
            `).join("");
        }
    } catch (err) {
        console.error("Error loading report:", err);
    }
}

function copyReportShareLink() {
    const id = document.getElementById("repBookingId").innerText;
    navigator.clipboard.writeText(`${window.location.origin}/#report-${id}`);
    showToast("Report verification link copied to clipboard!");
}

// 8. LAB TECHNICIAN / PATHOLOGIST PORTAL (LIS)
async function fetchAndRenderWorklist() {
    try {
        const res = await fetch('/api/lis/worklist');
        const json = await res.json();
        if (json.status !== 'success') return;

        const bookings = json.data;
        const tbody = document.getElementById("worklistTableBody");
        if (!tbody) return;

        document.getElementById("statTotalBookings").innerText = bookings.length;
        document.getElementById("statInProgress").innerText = bookings.filter(b => b.statusStep >= 2 && b.statusStep < 6).length;
        document.getElementById("statCompleted").innerText = bookings.filter(b => b.statusStep >= 6).length;

        tbody.innerHTML = bookings.map(b => `
            <tr>
                <td><strong>${b.bookingId}</strong><br><small style="color: var(--text-muted);">${b.createdDate}</small></td>
                <td>
                    <strong>${b.patientName}</strong> (${b.age}y / ${b.gender})<br>
                    <small style="color: var(--text-muted);">${b.phone}</small>
                </td>
                <td>${b.tests.join(", ")}</td>
                <td><span class="sub-badge" style="font-size: 0.75rem;">${b.collectionType}</span></td>
                <td><span class="badge-status ${b.statusStep >= 6 ? 'ready' : (b.statusStep >= 3 ? 'processing' : 'collected')}">${b.statusText}</span></td>
                <td>
                    <div style="display: flex; gap: 6px; flex-wrap: wrap;">
                        ${b.statusStep < 6 ? `
                            <button class="btn btn-primary btn-sm" onclick="advanceSampleWorkflow('${b.bookingId}')" title="Advance to next lab stage">
                                <i class="fa-solid fa-arrow-right"></i> Advance Stage
                            </button>
                        ` : `
                            <button class="btn btn-outline btn-sm" onclick="openReportForBooking('${b.bookingId}')">
                                <i class="fa-solid fa-file-pdf"></i> View Report
                            </button>
                        `}
                    </div>
                </td>
            </tr>
        `).join("");
    } catch (err) {
        console.error("Error fetching worklist:", err);
    }
}

async function advanceSampleWorkflow(bookingId) {
    try {
        const res = await fetch(`/api/lis/advance/${bookingId}`, { method: 'POST' });
        const json = await res.json();
        if (json.status === 'success') {
            showToast(`${bookingId} workflow advanced!`);
            fetchAndRenderWorklist();
        }
    } catch (err) {
        console.error("Error advancing workflow:", err);
    }
}

async function resetBackendData() {
    if (confirm("Reset database to initial demo dataset?")) {
        try {
            const res = await fetch('/api/lis/reset', { method: 'POST' });
            const json = await res.json();
            if (json.status === 'success') {
                showToast("Database successfully reset.");
                fetchAndRenderWorklist();
                loadCatalogAndPackages();
            }
        } catch (err) {
            console.error("Error resetting data:", err);
        }
    }
}

// ==========================================================================
// 9. AI PATHOLOGY ASSISTANT & RAG CHATBOT LOGIC
// ==========================================================================

async function loadAIStatusAndDocs() {
    try {
        const res = await fetch('/api/ai/status');
        const json = await res.json();
        if (json.status !== 'success') return;

        const data = json.data;
        const pillText = document.getElementById("aiModelBadgeText");
        const vectorEngineElem = document.getElementById("statVectorEngine");
        const docCountElem = document.getElementById("statDocCount");
        const chunkCountElem = document.getElementById("statChunkCount");
        const llmModelElem = document.getElementById("statLLMModel");
        const repoList = document.getElementById("docRepositoryList");

        if (pillText) {
            pillText.innerText = data.api_key_configured 
                ? `${data.model} (RAG Online)`
                : `Local Vector RAG Active`;
        }

        if (vectorEngineElem) vectorEngineElem.innerText = data.vector_backend;
        if (docCountElem) docCountElem.innerText = `${data.total_documents} Guides`;
        if (chunkCountElem) chunkCountElem.innerText = `${data.total_chunks} Chunks`;
        if (llmModelElem) llmModelElem.innerText = data.model;

        if (repoList && data.documents) {
            repoList.innerHTML = data.documents.map(d => `
                <div class="doc-pill-item">
                    <span><i class="fa-solid fa-file-lines" style="color: var(--accent-purple); margin-right: 6px;"></i>${d}</span>
                    <span class="sub-badge" style="font-size: 0.65rem;">Indexed</span>
                </div>
            `).join("");
        }
    } catch (err) {
        console.error("Error loading AI status:", err);
    }
}

async function handleChatSubmit(e) {
    if (e) e.preventDefault();
    const input = document.getElementById("chatInput");
    const query = input.value.trim();
    if (!query) return;

    // Clear input
    input.value = "";

    // Append User Message to Thread
    appendUserMessage(query);

    // Append Typing Indicator
    const typingId = appendTypingIndicator();

    try {
        const res = await fetch('/api/ai/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                message: query,
                history: chatConversationHistory
            })
        });

        const json = await res.json();
        removeTypingIndicator(typingId);

        if (json.status === 'success') {
            const data = json.data;
            appendBotMessage(data.answer, data.sources, data.model, data.mode);

            // Update conversation history
            chatConversationHistory.push({ role: "user", content: query });
            chatConversationHistory.push({ role: "assistant", content: data.answer });
            if (chatConversationHistory.length > 8) {
                chatConversationHistory = chatConversationHistory.slice(-8);
            }
        } else {
            appendBotMessage(`⚠️ Error: ${json.message || "Failed to process question."}`);
        }
    } catch (err) {
        removeTypingIndicator(typingId);
        appendBotMessage("⚠️ Server connection error. Please ensure the Flask backend is active.");
        console.error("Chat error:", err);
    }
}

function sendSuggestedQuery(text) {
    document.getElementById("chatInput").value = text;
    handleChatSubmit();
}

function appendUserMessage(text) {
    const container = document.getElementById("chatMessages");
    if (!container) return;

    const div = document.createElement("div");
    div.className = "chat-msg user-msg";
    div.innerHTML = `
        <div class="msg-avatar"><i class="fa-solid fa-user"></i></div>
        <div class="msg-bubble">
            <p>${escapeHtml(text)}</p>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function appendBotMessage(markdownText, sources = [], model = "ApexPath AI", mode = "RAG Grounded") {
    const container = document.getElementById("chatMessages");
    if (!container) return;

    // Render markdown safely
    const formattedHtml = typeof marked !== 'undefined' ? marked.parse(markdownText) : markdownText.replace(/\n/g, '<br>');

    // Format source citation cards if present
    let citationsHtml = "";
    if (sources && sources.length > 0) {
        citationsHtml = `
            <div class="citations-wrapper">
                <div class="citations-title"><i class="fa-solid fa-book-bookmark"></i> Retrieved Source Documents (${sources.length})</div>
                ${sources.map(s => `
                    <div class="citation-card">
                        <div class="cit-header">
                            <span><i class="fa-solid fa-file-medical"></i> ${escapeHtml(s.filename)}</span>
                            <span class="cit-score">Match: ${Math.round(s.similarity * 100)}%</span>
                        </div>
                        <div class="cit-snippet">"${escapeHtml(s.snippet)}"</div>
                    </div>
                `).join('')}
            </div>
        `;
    }

    const div = document.createElement("div");
    div.className = "chat-msg bot-msg";
    div.innerHTML = `
        <div class="msg-avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="msg-bubble">
            <div class="msg-sender-meta">
                <span class="sender-name">ApexPath AI (${escapeHtml(model)})</span>
                <span class="rag-tag"><i class="fa-solid fa-database"></i> ${escapeHtml(mode)}</span>
            </div>
            <div class="msg-body">
                ${formattedHtml}
                ${citationsHtml}
            </div>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
}

function appendTypingIndicator() {
    const container = document.getElementById("chatMessages");
    if (!container) return null;

    const id = `typing-${Date.now()}`;
    const div = document.createElement("div");
    div.id = id;
    div.className = "chat-msg bot-msg";
    div.innerHTML = `
        <div class="msg-avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="msg-bubble" style="padding: 12px 18px;">
            <div class="typing-indicator">
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
                <span class="typing-dot"></span>
            </div>
        </div>
    `;
    container.appendChild(div);
    container.scrollTop = container.scrollHeight;
    return id;
}

function removeTypingIndicator(id) {
    if (!id) return;
    const elem = document.getElementById(id);
    if (elem) elem.remove();
}

function updateFileSelection(input) {
    const label = document.getElementById("uploadLabel");
    if (input.files && input.files[0]) {
        label.innerText = `Selected: ${input.files[0].name} (${(input.files[0].size / 1024).toFixed(1)} KB)`;
    }
}

async function handleDocumentUpload(e) {
    e.preventDefault();
    const fileInput = document.getElementById("docFileInput");
    if (!fileInput.files || !fileInput.files[0]) {
        alert("Please select a pathology PDF, TXT, or MD document to upload.");
        return;
    }

    const formData = new FormData();
    formData.append("file", fileInput.files[0]);

    const btn = document.getElementById("btnUploadDoc");
    btn.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Parsing & Vectorizing...`;
    btn.disabled = true;

    try {
        const res = await fetch('/api/ai/upload', {
            method: 'POST',
            body: formData
        });
        const json = await res.json();

        btn.innerHTML = `<i class="fa-solid fa-upload"></i> Parse & Index into Vector Store`;
        btn.disabled = false;

        if (json.status === 'success') {
            showToast(json.message);
            fileInput.value = "";
            document.getElementById("uploadLabel").innerText = "Click or drop PDF / TXT / MD file here";
            loadAIStatusAndDocs();
        } else {
            alert(json.message || "Failed to upload document.");
        }
    } catch (err) {
        btn.innerHTML = `<i class="fa-solid fa-upload"></i> Parse & Index into Vector Store`;
        btn.disabled = false;
        alert("Upload error. Please check your network and Flask server.");
        console.error("Upload error:", err);
    }
}

async function reindexKnowledgeBase() {
    try {
        showToast("Reindexing vector database...");
        const res = await fetch('/api/ai/reindex', { method: 'POST' });
        const json = await res.json();
        if (json.status === 'success') {
            showToast(`Reindexed ${json.data.total_files} files (${json.data.total_chunks} chunks).`);
            loadAIStatusAndDocs();
        }
    } catch (err) {
        console.error("Reindex error:", err);
    }
}

function escapeHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

// 10. TOAST NOTIFICATION HELPER
function showToast(msg) {
    const toast = document.getElementById("toastNotification");
    const msgElem = document.getElementById("toastMessage");
    if (toast && msgElem) {
        msgElem.innerText = msg;
        toast.classList.add("show");
        setTimeout(() => toast.classList.remove("show"), 3500);
    }
}

// 11. INITIALIZE ON DOM LOAD
document.addEventListener("DOMContentLoaded", () => {
    const bDateInput = document.getElementById("bDate");
    if (bDateInput) {
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);
        bDateInput.value = tomorrow.toISOString().split("T")[0];
        bDateInput.min = new Date().toISOString().split("T")[0];
    }

    loadCatalogAndPackages();
    loadOfficialReport();
    fetchAndRenderWorklist();
    loadAIStatusAndDocs();
});
