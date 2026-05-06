from flask import Flask, request, jsonify, make_response, render_template_string
import requests
import binascii
import jwt
import urllib3
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder

try:
    import my_pb2
    import output_pb2
except ImportError:
    pass

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

FREEFIRE_VERSION = "OB53"

KEY = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
IV = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])

BIO_HEADERS = {
    "Expect": "100-continue",
    "X-Unity-Version": "2018.4.11f1",
    "X-GA": "v1 1",
    "ReleaseVersion": FREEFIRE_VERSION,
    "Content-Type": "application/x-www-form-urlencoded",
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
    "Connection": "Keep-Alive",
    "Accept-Encoding": "gzip",
}

LOGIN_HEADERS = {
    "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_Z01QD Build/PI)",
    "Connection": "Keep-Alive",
    "Accept-Encoding": "gzip",
    "Content-Type": "application/octet-stream",
    "Expect": "100-continue",
    "X-Unity-Version": "2018.4.11f1",
    "X-GA": "v1 1",
    "ReleaseVersion": FREEFIRE_VERSION
}

REGION_CONFIG = {
    "IND": {"login": "https://loginbp.ggpolarbear.com", "server": "https://client.ind.freefiremobile.com"},
    "ME":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggblueshark.com"},
    "VN":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
    "BD":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
    "PK":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggblueshark.com"},
    "SG":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
    "BR":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://client.us.freefiremobile.com"},
    "NA":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://client.us.freefiremobile.com"},
    "ID":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
    "RU":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
    "TH":  {"login": "https://loginbp.ggpolarbear.com", "server": "https://clientbp.ggpolarbear.com"},
}

DEFAULT_REGION = "ME"

_sym_db = _symbol_database.Default()
DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(
    b'\n\ndata.proto\"\xbb\x01\n\x04\x44\x61ta\x12\x0f\n\x07\x66ield_2\x18\x02 \x01(\x05\x12\x1e\n\x07\x66ield_5\x18\x05 \x01(\x0b\x32\r.EmptyMessage\x12\x1e\n\x07\x66ield_6\x18\x06 \x01(\x0b\x32\r.EmptyMessage\x12\x0f\n\x07\x66ield_8\x18\x08 \x01(\t\x12\x0f\n\x07\x66ield_9\x18\t \x01(\x05\x12\x1f\n\x08\x66ield_11\x18\x0b \x01(\x0b\x32\r.EmptyMessage\x12\x1f\n\x08\x66ield_12\x18\x0c \x01(\x0b\x32\r.EmptyMessage\"\x0e\n\x0c\x45mptyMessageb\x06proto3'
)
_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'data1_pb2', _globals)
BioData = _sym_db.GetSymbol('Data')
EmptyMessage = _sym_db.GetSymbol('EmptyMessage')

# ─────────────────────────────────────────────
#  HTML TEMPLATE  (index.php theme integrated)
# ─────────────────────────────────────────────
INDEX_HTML = """<!DOCTYPE html>
<html lang="en" class="dark-style layout-menu-fixed layout-compact" dir="ltr"
      data-theme="theme-default"
      data-assets-path="https://cdn-bt4team.pages.dev/assets/"
      data-style="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, user-scalable=no,
        minimum-scale=1.0, maximum-scale=1.0" />
  <title>FF Bio Upload ｜ Blue Triple 4</title>

  <link rel="icon" type="image/x-icon"
        href="https://cdn-bt4team.pages.dev/assets/img/favicon/favicon.ico" />

  <!-- Fonts -->
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Public+Sans:ital,wght@0,300;0,400;0,500;0,600;0,700;1,300;1,400;1,500;1,600;1,700&display=swap" rel="stylesheet" />

  <!-- Icons -->
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/fonts/fontawesome.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/fonts/tabler-icons.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/fonts/flag-icons.css" />

  <!-- Core CSS -->
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/css/rtl/core.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/css/rtl/theme-default.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/css/demo.css" />

  <!-- Vendors CSS -->
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/node-waves/node-waves.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/perfect-scrollbar/perfect-scrollbar.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/typeahead-js/typeahead.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/apex-charts/apex-charts.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/swiper/swiper.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/datatables-bs5/datatables.bootstrap5.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/datatables-responsive-bs5/responsive.bootstrap5.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/libs/datatables-checkboxes-jquery/datatables.checkboxes.css" />
  <link rel="stylesheet" href="https://cdn-bt4team.pages.dev/assets/vendor/css/pages/cards-advance.css" />

  <!-- Helpers -->
  <script src="https://cdn-bt4team.pages.dev/assets/vendor/js/helpers.js"></script>
  <script src="https://cdn-bt4team.pages.dev/assets/vendor/js/template-customizer.js"></script>
  <script src="https://cdn-bt4team.pages.dev/assets/js/config.js"></script>

  <style>
    .result-box { display: none; margin-top: 1.5rem; }
    .result-box.show { display: block; }
    .spinner-border { width: 1.2rem; height: 1.2rem; }
    .tab-btn { cursor: pointer; }
    .tab-btn.active { background: rgba(105,108,255,.16); color: #696cff !important; }
    .field-row { margin-bottom: .85rem; }
    pre.response-raw {
      background: rgba(0,0,0,.25);
      border-radius: .4rem;
      padding: .75rem 1rem;
      font-size: .78rem;
      white-space: pre-wrap;
      word-break: break-all;
      max-height: 220px;
      overflow-y: auto;
    }
    .badge-status { font-size: .82rem; padding: .35em .65em; }
  </style>
</head>

<body>
<!-- Layout wrapper -->
<div class="layout-wrapper layout-navbar-full layout-horizontal layout-without-menu">
  <div class="layout-container">

    <!-- Navbar -->
    <nav class="layout-navbar navbar navbar-expand-xl align-items-center bg-navbar-theme" id="layout-navbar">
      <div class="container-xxl">
        <div class="navbar-nav-right d-flex align-items-center justify-content-between w-100">
          <div class="d-flex align-items-center gap-2">
            <img src="https://cdn-bt4team.pages.dev/assets/img/favicon/favicon.ico"
                 width="28" height="28" alt="BT4" />
            <span class="app-brand-text demo menu-text fw-bold">BT4 Team</span>
          </div>
          <span class="text-muted small">Free Fire Bio Upload Tool</span>
        </div>
      </div>
    </nav>
    <!-- / Navbar -->

    <!-- Layout page -->
    <div class="layout-page">
      <div class="content-wrapper">
        <div class="container-xxl flex-grow-1 container-p-y">
          <div class="row g-6 justify-content-center">

            <!-- ── Left: Profile / About ── -->
            <div class="col-md-4">

              <!-- Profile card -->
              <div class="card mb-4">
                <div class="card-body text-center py-4">
                  <img src="https://cdn-bt4team.pages.dev/assets/img/favicon/favicon.ico"
                       alt="Profile" class="img-fluid rounded-circle mb-3"
                       style="width:70px;height:70px;" />
                  <h5 class="card-title mb-0">Blue Triple 4</h5>
                  <small class="text-muted">MD Pavel Hassan</small>
                </div>
              </div>

              <!-- Personal Info -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5 class="card-title mb-0">Personal Information</h5>
                </div>
                <div class="card-body">
                  <ul class="list-unstyled mb-0" style="line-height:2">
                    <li><strong>Full Name:</strong> MD Pavel Hassan</li>
                    <li><strong>Date of Birth:</strong> April 6, 2009</li>
                    <li><strong>Current Status:</strong> Class 8 [Studying]</li>
                    <li><strong>Country:</strong> Bangladesh</li>
                    <li><strong>Owner of:</strong> BT4 Team</li>
                    <li><strong>Hobbies:</strong> Coding &amp; digital innovation</li>
                  </ul>
                </div>
              </div>

              <!-- Contact -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5 class="card-title mb-0">Contact Information</h5>
                </div>
                <div class="card-body">
                  <ul class="list-unstyled mb-0" style="line-height:2">
                    <li><i class="ti ti-brand-telegram me-1 text-primary"></i>
                      <a href="https://t.me/BlueTriple4" target="_blank">@BlueTriple4</a></li>
                    <li><i class="ti ti-brand-discord me-1 text-primary"></i>
                      <a href="https://discord.gg/sWbUYFJb" target="_blank">@bluetriple4.bt4</a></li>
                    <li><i class="ti ti-brand-whatsapp me-1 text-primary"></i>
                      <a href="https://wa.me/+8801986629124">+8801986629124</a></li>
                    <li><i class="ti ti-mail me-1 text-primary"></i>
                      <a href="mailto:bluetriple4official@gmail.com">bluetriple4official@gmail.com</a></li>
                  </ul>
                </div>
              </div>

              <!-- Team Info -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5 class="card-title mb-0">Team Information</h5>
                </div>
                <div class="card-body">
                  <ul class="list-unstyled mb-0" style="line-height:2">
                    <li><i class="ti ti-brand-telegram me-1 text-primary"></i>
                      <a href="https://t.me/BT4TeamOfficial" target="_blank">@BT4TeamOfficial</a></li>
                    <li><i class="ti ti-brand-discord me-1 text-primary"></i>
                      <a href="https://discord.gg/emcxZfgk" target="_blank">BT4 Team Server</a></li>
                  </ul>
                </div>
              </div>

            </div>
            <!-- / Left column -->

            <!-- ── Right: Bio Upload Tool ── -->
            <div class="col-md-8">

              <!-- About -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5 class="card-title mb-0">About Blue Triple 4</h5>
                </div>
                <div class="card-body">
                  <p class="mb-0">Hello! I'm MD Pavel Hassan, a passionate student from Bangladesh
                  currently in Class 8. I have a keen interest in technology and enjoy exploring the
                  world of coding and digital innovation. This tool lets you update your Free Fire
                  bio using your JWT, UID/Password, or Access Token.</p>
                </div>
              </div>

              <!-- ── Bio Upload Tool ── -->
              <div class="card mb-4">
                <div class="card-header d-flex align-items-center justify-content-between">
                  <h5 class="card-title mb-0">
                    <i class="ti ti-edit me-2 text-primary"></i>Free Fire Bio Upload
                  </h5>
                  <span class="badge bg-label-success">OB53</span>
                </div>
                <div class="card-body">

                  <!-- Login method tabs -->
                  <div class="d-flex gap-2 mb-4 flex-wrap">
                    <button class="btn btn-sm btn-label-secondary tab-btn active"
                            onclick="switchTab('jwt', this)">
                      <i class="ti ti-key me-1"></i>JWT Token
                    </button>
                    <button class="btn btn-sm btn-label-secondary tab-btn"
                            onclick="switchTab('uidpass', this)">
                      <i class="ti ti-user me-1"></i>UID / Password
                    </button>
                    <button class="btn btn-sm btn-label-secondary tab-btn"
                            onclick="switchTab('access', this)">
                      <i class="ti ti-shield-lock me-1"></i>Access Token
                    </button>
                  </div>

                  <!-- JWT tab -->
                  <div id="tab-jwt">
                    <div class="field-row">
                      <label class="form-label">JWT Token</label>
                      <textarea id="jwt_token" class="form-control" rows="3"
                                placeholder="Paste your JWT token here…"></textarea>
                    </div>
                  </div>

                  <!-- UID/Pass tab -->
                  <div id="tab-uidpass" style="display:none">
                    <div class="row g-3">
                      <div class="col-sm-6 field-row">
                        <label class="form-label">Player UID</label>
                        <input id="uid" type="text" class="form-control" placeholder="e.g. 123456789" />
                      </div>
                      <div class="col-sm-6 field-row">
                        <label class="form-label">Password</label>
                        <input id="password" type="password" class="form-control" placeholder="••••••••" />
                      </div>
                    </div>
                  </div>

                  <!-- Access Token tab -->
                  <div id="tab-access" style="display:none">
                    <div class="field-row">
                      <label class="form-label">Access Token</label>
                      <textarea id="access_token" class="form-control" rows="3"
                                placeholder="Paste your access token here…"></textarea>
                    </div>
                  </div>

                  <!-- Common fields -->
                  <div class="row g-3 mt-1">
                    <div class="col-sm-8 field-row">
                      <label class="form-label">Bio Text</label>
                      <input id="bio_text" type="text" class="form-control"
                             placeholder="Your new Free Fire bio…" maxlength="100" />
                      <div class="form-text" id="bio_counter">0 / 100</div>
                    </div>
                    <div class="col-sm-4 field-row">
                      <label class="form-label">Region</label>
                      <select id="region" class="form-select">
                        <option value="ME" selected>ME – Middle East</option>
                        <option value="IND">IND – India</option>
                        <option value="BD">BD – Bangladesh</option>
                        <option value="PK">PK – Pakistan</option>
                        <option value="VN">VN – Vietnam</option>
                        <option value="SG">SG – Singapore</option>
                        <option value="ID">ID – Indonesia</option>
                        <option value="BR">BR – Brazil</option>
                        <option value="NA">NA – North America</option>
                        <option value="RU">RU – Russia</option>
                        <option value="TH">TH – Thailand</option>
                      </select>
                    </div>
                  </div>

                  <button class="btn btn-primary w-100 mt-2" onclick="submitBio()" id="submit-btn">
                    <span id="btn-text"><i class="ti ti-upload me-1"></i>Upload Bio</span>
                    <span id="btn-spinner" style="display:none">
                      <span class="spinner-border spinner-border-sm me-1"></span>Uploading…
                    </span>
                  </button>

                  <!-- Result box -->
                  <div class="result-box" id="result-box">
                    <hr />
                    <h6 class="mb-3">Result</h6>
                    <div class="row g-2 mb-2">
                      <div class="col-auto">
                        <span class="text-muted small">Status:</span>
                        <span id="res-status" class="badge badge-status bg-label-secondary ms-1"></span>
                      </div>
                      <div class="col-auto">
                        <span class="text-muted small">Code:</span>
                        <span id="res-code" class="fw-bold ms-1"></span>
                      </div>
                      <div class="col-auto">
                        <span class="text-muted small">Login Method:</span>
                        <span id="res-method" class="ms-1"></span>
                      </div>
                    </div>
                    <div class="row g-2 mb-2">
                      <div class="col-auto">
                        <span class="text-muted small">UID:</span>
                        <span id="res-uid" class="ms-1 fw-semibold"></span>
                      </div>
                      <div class="col-auto">
                        <span class="text-muted small">Region:</span>
                        <span id="res-region" class="ms-1"></span>
                      </div>
                    </div>
                    <label class="form-label small mt-2">Server Raw Response</label>
                    <pre class="response-raw" id="res-raw"></pre>
                  </div>

                </div>
              </div>
              <!-- / Bio Upload Tool -->

              <!-- API Reference card -->
              <div class="card mb-4">
                <div class="card-header">
                  <h5 class="card-title mb-0">
                    <i class="ti ti-code me-2 text-warning"></i>API Reference
                  </h5>
                </div>
                <div class="card-body">
                  <p class="mb-2 small text-muted">
                    You can also call the endpoint directly:
                  </p>
                  <pre class="response-raw">GET /bio_upload?bio=YOUR_BIO&jwt=JWT_TOKEN&region=ME
GET /bio_upload?bio=YOUR_BIO&uid=UID&pass=PASSWORD&region=IND
GET /bio_upload?bio=YOUR_BIO&access=ACCESS_TOKEN&region=BD</pre>
                  <p class="mt-2 mb-0 small text-muted">
                    Supported regions:
                    <strong>ME, IND, BD, PK, VN, SG, ID, BR, NA, RU, TH</strong>
                  </p>
                </div>
              </div>

            </div>
            <!-- / Right column -->

          </div>
        </div>

        <!-- Footer -->
        <footer class="content-footer footer bg-footer-theme">
          <div class="container-xxl">
            <div class="footer-container d-flex align-items-center justify-content-between py-4 flex-md-row flex-column">
              <div class="text-body">
                © Copyright <a href="https://bt4team.com/" target="_blank" class="footer-link">BT4 Team</a>
                2023 – <script>document.write(new Date().getFullYear());</script>
              </div>
              <div class="text-muted small">Free Fire Bio Upload Tool v1.0</div>
            </div>
          </div>
        </footer>
      </div>
    </div>
    <!-- / Layout page -->

  </div>
</div>

<div class="layout-overlay layout-menu-toggle"></div>
<div class="drag-target"></div>

<!-- Core JS -->
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/jquery/jquery.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/popper/popper.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/js/bootstrap.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/node-waves/node-waves.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/perfect-scrollbar/perfect-scrollbar.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/hammer/hammer.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/i18n/i18n.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/typeahead-js/typeahead.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/js/menu.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/apex-charts/apexcharts.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/swiper/swiper.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/vendor/libs/datatables-bs5/datatables-bootstrap5.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/js/main.js"></script>
<script src="https://cdn-bt4team.pages.dev/assets/js/dashboards-analytics.js"></script>

<script>
  let currentTab = 'jwt';

  // Bio character counter
  document.getElementById('bio_text').addEventListener('input', function () {
    document.getElementById('bio_counter').textContent = this.value.length + ' / 100';
  });

  function switchTab(tab, btn) {
    currentTab = tab;
    ['jwt', 'uidpass', 'access'].forEach(t => {
      document.getElementById('tab-' + t).style.display = (t === tab) ? 'block' : 'none';
    });
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
  }

  async function submitBio() {
    const bio    = document.getElementById('bio_text').value.trim();
    const region = document.getElementById('region').value;

    if (!bio) { alert('Please enter a bio text.'); return; }

    const params = new URLSearchParams({ bio, region });

    if (currentTab === 'jwt') {
      const jwt = document.getElementById('jwt_token').value.trim();
      if (!jwt) { alert('Please enter your JWT token.'); return; }
      params.append('jwt', jwt);
    } else if (currentTab === 'uidpass') {
      const uid  = document.getElementById('uid').value.trim();
      const pass = document.getElementById('password').value.trim();
      if (!uid || !pass) { alert('Please enter both UID and Password.'); return; }
      params.append('uid', uid);
      params.append('pass', pass);
    } else {
      const access = document.getElementById('access_token').value.trim();
      if (!access) { alert('Please enter your Access Token.'); return; }
      params.append('access', access);
    }

    // Show spinner
    document.getElementById('btn-text').style.display    = 'none';
    document.getElementById('btn-spinner').style.display = 'inline-flex';
    document.getElementById('submit-btn').disabled = true;
    document.getElementById('result-box').classList.remove('show');

    try {
      const res  = await fetch('/bio_upload?' + params.toString());
      const data = await res.json();

      // Populate result
      const statusEl = document.getElementById('res-status');
      statusEl.textContent = data.status || '-';
      statusEl.className   = 'badge badge-status ms-1 ' +
        (data.code === 200 ? 'bg-label-success' : 'bg-label-danger');

      document.getElementById('res-code').textContent   = data.code   || '-';
      document.getElementById('res-method').textContent = data.login_method || '-';
      document.getElementById('res-uid').textContent    = data.uid    || '-';
      document.getElementById('res-region').textContent = (data.region || '-') + ' / ' + (data.selected_region || '-');
      document.getElementById('res-raw').textContent    = data.server_response || 'N/A';

      document.getElementById('result-box').classList.add('show');
    } catch (err) {
      alert('Request failed: ' + err.message);
    } finally {
      document.getElementById('btn-text').style.display    = 'inline';
      document.getElementById('btn-spinner').style.display = 'none';
      document.getElementById('submit-btn').disabled = false;
    }
  }
</script>
</body>
</html>"""


# ─────────────────────────────────────────────
#  HELPER FUNCTIONS  (unchanged logic)
# ─────────────────────────────────────────────

def encrypt_data(data_bytes):
    cipher = AES.new(KEY, AES.MODE_CBC, IV)
    padded = pad(data_bytes, AES.block_size)
    return cipher.encrypt(padded)

def get_name_region_from_reward(access_token):
    try:
        uid_url = "https://prod-api.reward.ff.garena.com/redemption/api/auth/inspect_token/"
        uid_headers = {
            "authority": "prod-api.reward.ff.garena.com",
            "accept": "application/json, text/plain, */*",
            "accept-encoding": "gzip, deflate, br",
            "accept-language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7",
            "access-token": access_token,
            "origin": "https://reward.ff.garena.com",
            "referer": "https://reward.ff.garena.com/",
            "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        }
        uid_res  = requests.get(uid_url, headers=uid_headers, verify=False)
        uid_data = uid_res.json()
        return uid_data.get("uid"), uid_data.get("name"), uid_data.get("region")
    except Exception:
        return None, None, None

def get_openid_from_shop2game(uid):
    if not uid:
        return None
    try:
        openid_url = "https://topup.pk/api/auth/player_id_login"
        openid_headers = {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json",
            "Origin": "https://topup.pk",
            "Referer": "https://topup.pk/",
            "User-Agent": "Mozilla/5.0 (Linux; Android 15; RMX5070) AppleWebKit/537.36 Chrome/138.0.7204.157 Mobile Safari/537.36",
        }
        payload = {"app_id": 100067, "login_id": str(uid)}
        res  = requests.post(openid_url, headers=openid_headers, json=payload, verify=False)
        data = res.json()
        return data.get("open_id")
    except Exception:
        return None

def decode_jwt_info(token):
    try:
        decoded = jwt.decode(token, options={"verify_signature": False})
        return str(decoded.get("account_id")), decoded.get("nickname"), decoded.get("lock_region")
    except Exception:
        return None, None, None

def perform_major_login(access_token, open_id, login_url):
    platforms = [8, 3, 4, 6]
    for platform_type in platforms:
        try:
            game_data = my_pb2.GameData()
            game_data.timestamp        = "2024-12-05 18:15:32"
            game_data.game_name        = "free fire"
            game_data.game_version     = 1
            game_data.version_code     = "1.123.4"
            game_data.os_info          = "Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)"
            game_data.device_type      = "Handheld"
            game_data.network_provider = "Verizon Wireless"
            game_data.connection_type  = "WIFI"
            game_data.screen_width     = 1280
            game_data.screen_height    = 960
            game_data.gpu_name         = "Adreno (TM) 640"
            game_data.gpu_version      = "OpenGL ES 3.0"
            game_data.user_id          = "Google|74b585a9-0268-4ad3-8f36-ef41d2e53610"
            game_data.ip_address       = "172.190.111.97"
            game_data.language         = "en"
            game_data.open_id          = open_id
            game_data.access_token     = access_token
            game_data.platform_type    = platform_type
            game_data.field_99         = str(platform_type)
            game_data.field_100        = str(platform_type)

            serialized_data  = game_data.SerializeToString()
            encrypted        = encrypt_data(serialized_data)
            hex_encrypted    = binascii.hexlify(encrypted).decode('utf-8')
            edata            = bytes.fromhex(hex_encrypted)

            major_login_url  = f"{login_url}/MajorLogin"
            response = requests.post(major_login_url, data=edata,
                                     headers=LOGIN_HEADERS, verify=False, timeout=10)

            if response.status_code == 200:
                data_dict = None
                try:
                    example_msg = output_pb2.Garena_420()
                    example_msg.ParseFromString(response.content)
                    data_dict = {f.name: getattr(example_msg, f.name)
                                 for f in example_msg.DESCRIPTOR.fields
                                 if f.name == "token"}
                except Exception:
                    pass
                if data_dict and "token" in data_dict:
                    return data_dict["token"]
        except Exception:
            continue
    return None

def perform_guest_login(uid, password):
    payload = {
        'uid': uid, 'password': password,
        'response_type': "token", 'client_type': "2",
        'client_secret': "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        'client_id': "100067"
    }
    headers = {
        'User-Agent': "GarenaMSDK/4.0.19P9(SM-M526B ;Android 13;pt;BR;)",
        'Connection': "Keep-Alive"
    }
    oauth_url = "https://100067.connect.garena.com/oauth/guest/token/grant"
    try:
        resp = requests.post(oauth_url, data=payload, headers=headers, timeout=10, verify=False)
        data = resp.json()
        if 'access_token' in data:
            return data['access_token'], data.get('open_id')
    except Exception:
        pass
    return None, None

def upload_bio_request(jwt_token, bio_text, server_url):
    try:
        data = BioData()
        data.field_2 = 17
        data.field_5.CopyFrom(EmptyMessage())
        data.field_6.CopyFrom(EmptyMessage())
        data.field_8 = bio_text
        data.field_9 = 1
        data.field_11.CopyFrom(EmptyMessage())
        data.field_12.CopyFrom(EmptyMessage())

        data_bytes = data.SerializeToString()
        encrypted  = encrypt_data(data_bytes)

        headers = BIO_HEADERS.copy()
        headers["Authorization"] = f"Bearer {jwt_token}"

        update_url = f"{server_url}/UpdateSocialBasicInfo"
        resp = requests.post(update_url, headers=headers, data=encrypted, timeout=20, verify=False)

        if   resp.status_code == 200: status_text = "✅ Success"
        elif resp.status_code == 401: status_text = "❌ Unauthorized (Invalid JWT)"
        else:                          status_text = f"⚠️ Status {resp.status_code}"

        raw_hex = binascii.hexlify(resp.content).decode('utf-8')
        return {"status": status_text, "code": resp.status_code,
                "bio": bio_text, "server_response": raw_hex}
    except Exception as e:
        return {"status": f"Error: {str(e)}", "code": 500,
                "bio": bio_text, "server_response": "N/A"}


# ─────────────────────────────────────────────
#  ROUTES
# ─────────────────────────────────────────────

@app.route("/", methods=["GET"])
def index():
    """Serves the BT4 Team themed web UI."""
    return render_template_string(INDEX_HTML)


@app.route("/bio_upload", methods=["GET", "POST"])
def combined_bio_upload():
    bio          = request.args.get("bio")          or request.form.get("bio")
    jwt_token    = request.args.get("jwt")          or request.form.get("jwt")
    uid          = request.args.get("uid")          or request.form.get("uid")
    password     = request.args.get("pass")         or request.form.get("pass")
    access_token = (request.args.get("access")      or request.form.get("access")
                    or request.args.get("access_token"))
    region       = (request.args.get("region")      or request.form.get("region")
                    or DEFAULT_REGION).upper()

    if not bio:
        return jsonify({"status": "❌ Error", "code": 400,
                        "error": "Missing 'bio' parameter"}), 400

    if region not in REGION_CONFIG:
        return jsonify({"status": "❌ Error", "code": 400,
                        "error": f"Unsupported region '{region}'. Supported: {list(REGION_CONFIG.keys())}"}), 400

    login_url  = REGION_CONFIG[region]["login"]
    server_url = REGION_CONFIG[region]["server"]

    final_jwt = final_open_id = final_access_token = None
    final_uid = final_name = final_region = None
    login_method = "Direct JWT"

    if jwt_token:
        final_jwt = jwt_token
        final_uid, final_name, final_region = decode_jwt_info(jwt_token)

    elif uid and password:
        login_method = "UID/Pass Login"
        acc_token, login_openid = perform_guest_login(uid, password)
        if acc_token and login_openid:
            final_access_token = acc_token
            final_open_id      = login_openid
            final_jwt          = perform_major_login(acc_token, login_openid, login_url)
            if final_jwt:
                final_uid, final_name, final_region = decode_jwt_info(final_jwt)
            else:
                return jsonify({"status": "❌ JWT Generation Failed", "code": 500}), 500
        else:
            return jsonify({"status": "❌ Guest Login Failed (Check UID/Pass)", "code": 401}), 401

    elif access_token:
        login_method       = "Access Token Login"
        final_access_token = access_token
        final_uid, final_name, final_region = get_name_region_from_reward(access_token)
        if not final_uid:
            return jsonify({"status": "❌ Invalid Access Token", "code": 400}), 400
        final_open_id = get_openid_from_shop2game(final_uid)
        if final_open_id:
            final_jwt = perform_major_login(access_token, final_open_id, login_url)
        else:
            return jsonify({"status": "❌ Shop2Game OpenID Fetch Failed", "code": 400}), 400

    else:
        return jsonify({"status": "❌ Error", "code": 400,
                        "error": "Provide JWT, or UID/Pass, or Access Token"}), 400

    if not final_jwt:
        return jsonify({"status": "❌ JWT Generation Failed", "code": 500}), 500

    result = upload_bio_request(final_jwt, bio, server_url)

    response_data = {
        "status":           result["status"],
        "login_method":     login_method,
        "code":             result["code"],
        "bio":              result["bio"],
        "uid":              str(final_uid) if final_uid else None,
        "region":           final_region,
        "selected_region":  region,
        "open_id":          final_open_id,
        "access_token":     final_access_token,
        "server_response":  result["server_response"],
        "generated_jwt":    final_jwt,
    }

    response = make_response(jsonify(response_data))
    response.headers["Content-Type"] = "application/json"
    return response


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
