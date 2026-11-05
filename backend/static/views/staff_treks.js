const StaffTreksView = {
  data() {
    return {
      treks: [],
      slots: {},
      selected: null,
      participants: [],
      loaded: false,
      error: "",
      success: "",
      busy: false,
      badges: { Pending: "text-bg-warning", Approved: "badge-approved", Open: "text-bg-success", Closed: "text-bg-secondary", Completed: "text-bg-primary" },
      bookingBadges: { Booked: "text-bg-success", Completed: "text-bg-primary" },
    };
  },
  created() {
    this.load();
  },
  methods: {
    async load() {
      try {
        this.treks = (await api("/api/staff/treks")).treks;
        this.slots = Object.fromEntries(this.treks.map((t) => [t.id, t.total_slots]));
      } catch (e) {
        this.error = e.message;
      }
      this.loaded = true;
    },
    async loadParticipants() {
      this.participants = (await api(`/api/staff/treks/${this.selected.id}/participants`)).participants;
    },
    // Runs one staff action, shows its message and refreshes the list and the open participant panel
    async act(path, method, body) {
      this.busy = true;
      this.error = "";
      this.success = "";
      try {
        this.success = (await api(path, method, body)).message;
        await this.load();
        if (this.selected) await this.loadParticipants();
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
    saveSlots(trek) {
      this.act(`/api/staff/treks/${trek.id}/slots`, "PUT", { total_slots: this.slots[trek.id] });
    },
    setStatus(trek, status) {
      this.act(`/api/staff/treks/${trek.id}/status`, "POST", { status });
    },
    start(trek) {
      this.act(`/api/staff/treks/${trek.id}/start`, "POST");
    },
    complete(trek) {
      if (confirm(`Mark ${trek.name} as completed? All booked participants become Completed.`)) this.act(`/api/staff/treks/${trek.id}/complete`, "POST");
    },
    remove(booking) {
      if (confirm(`Remove ${booking.name} from ${this.selected.name}?`)) this.act(`/api/staff/treks/${this.selected.id}/participants/${booking.id}/remove`, "POST");
    },
    async showParticipants(trek) {
      this.selected = trek;
      this.error = "";
      this.success = "";
      try {
        await this.loadParticipants();
      } catch (e) {
        this.error = e.message;
      }
    },
  },
  template: `
    <div class="container py-4">
      <h1 class="h4 fw-bold mb-3">My treks</h1>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>
      <div v-if="loaded && !treks.length" class="card border-0 shadow-sm">
        <div class="card-body text-center text-muted py-5">No treks assigned to you yet</div>
      </div>
      <div v-if="treks.length" class="card border-0 shadow-sm mb-4">
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Trek</th>
                <th>Dates</th>
                <th>Status</th>
                <th>Registered</th>
                <th>Slots</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="trek in treks" :key="trek.id">
                <td>
                  <div class="fw-semibold">{{ trek.name }}</div>
                  <div class="small text-muted">{{ trek.location }}, {{ trek.difficulty }}</div>
                </td>
                <td class="text-nowrap">{{ trek.start_date }} to {{ trek.end_date }}<div class="small text-muted">{{ trek.duration_days }} days</div></td>
                <td>
                  <span class="badge rounded-pill" :class="badges[trek.status]">{{ trek.status }}</span>
                  <div v-if="trek.started_at" class="small text-muted">Started</div>
                </td>
                <td>{{ trek.registered }}</td>
                <td class="text-nowrap">
                  <div class="small text-muted mb-1">{{ trek.available_slots }} of {{ trek.total_slots }} free</div>
                  <div class="input-group input-group-sm" style="width: 8rem">
                    <input type="number" min="0" class="form-control" v-model.number="slots[trek.id]">
                    <button class="btn btn-outline-secondary" :disabled="busy" @click="saveSlots(trek)">Save</button>
                  </div>
                </td>
                <td>
                  <div class="d-flex flex-wrap gap-1 justify-content-end">
                    <button v-if="!trek.started_at && (trek.status === 'Approved' || trek.status === 'Closed')" class="btn btn-sm btn-outline-success" :disabled="busy" @click="setStatus(trek, 'Open')">Open</button>
                    <button v-if="trek.status === 'Open'" class="btn btn-sm btn-outline-secondary" :disabled="busy" @click="setStatus(trek, 'Closed')">Close</button>
                    <button v-if="!trek.started_at && (trek.status === 'Open' || trek.status === 'Closed')" class="btn btn-sm btn-outline-primary" :disabled="busy" @click="start(trek)">Mark started</button>
                    <button v-if="trek.started_at && trek.status !== 'Completed'" class="btn btn-sm btn-outline-primary" :disabled="busy" @click="complete(trek)">Mark completed</button>
                    <button class="btn btn-sm btn-outline-dark" :disabled="busy" @click="showParticipants(trek)">Participants</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="selected" class="card border-0 shadow-sm">
        <div class="card-body">
          <h2 class="h5 fw-bold mb-3">Participants: {{ selected.name }}</h2>
          <p v-if="!participants.length" class="text-muted mb-0">No participants yet.</p>
          <div v-else class="table-responsive">
            <table class="table align-middle mb-0">
              <thead class="table-light">
                <tr>
                  <th>Name</th>
                  <th>Email</th>
                  <th>Phone</th>
                  <th>Booked on</th>
                  <th>Status</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="booking in participants" :key="booking.id">
                  <td class="fw-semibold">{{ booking.name }}</td>
                  <td>{{ booking.email }}</td>
                  <td>{{ booking.phone || "-" }}</td>
                  <td class="text-nowrap">{{ booking.booking_date }}</td>
                  <td><span class="badge rounded-pill" :class="bookingBadges[booking.status]">{{ booking.status }}</span></td>
                  <td class="text-end">
                    <button v-if="booking.status === 'Booked'" class="btn btn-sm btn-outline-danger" :disabled="busy" @click="remove(booking)">Remove</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  `,
};
