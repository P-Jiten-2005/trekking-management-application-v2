const UserTreksView = {
  data() {
    return { treks: [], loaded: false, error: "", success: "", busy: false, badges: { Approved: "badge-approved", Open: "text-bg-success" } };
  },
  created() {
    this.load();
  },
  methods: {
    async load() {
      try {
        this.treks = (await api("/api/user/treks")).treks;
      } catch (e) {
        this.error = e.message;
      }
      this.loaded = true;
    },
    async book(trek) {
      this.busy = true;
      this.error = "";
      this.success = "";
      try {
        await api(`/api/user/treks/${trek.id}/book`, "POST");
        this.success = `Booked ${trek.name}. See My bookings.`;
        await this.load();
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
  },
  template: `
    <div class="container py-4">
      <h1 class="h4 fw-bold mb-3">Available treks</h1>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>
      <div v-if="loaded && !treks.length" class="card border-0 shadow-sm">
        <div class="card-body text-center text-muted py-5">No treks are open for booking yet. Check back soon.</div>
      </div>
      <div class="row g-4">
        <div v-for="trek in treks" :key="trek.id" class="col-12 col-md-6 col-lg-4">
          <div class="card border-0 shadow-sm h-100">
            <div class="card-body d-flex flex-column">
              <h2 class="h5 fw-bold">{{ trek.name }} <span class="badge rounded-pill fs-6 align-middle" :class="badges[trek.status]">{{ trek.status === "Open" ? "Open" : "Not open yet" }}</span></h2>
              <p class="text-muted small mb-2">{{ trek.location }}, {{ trek.difficulty }}</p>
              <p class="small mb-2">{{ trek.start_date }} to {{ trek.end_date }} ({{ trek.duration_days }} days)</p>
              <p class="small mb-2">{{ trek.available_slots }} slots left</p>
              <p v-if="trek.description" class="small mb-2">{{ trek.description }}</p>
              <p v-if="trek.instructions" class="small text-muted mb-3">{{ trek.instructions }}</p>
              <button v-if="trek.status === 'Open'" class="btn btn-brand mt-auto" :disabled="busy || trek.available_slots < 1" @click="book(trek)">Book</button>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
};
