const UserDashboardView = {
  data() {
    return {
      treks: [],
      bookings: [],
      loaded: false,
      error: "",
      badges: { Pending: "text-bg-warning", Approved: "badge-approved", Open: "text-bg-success", Closed: "text-bg-secondary", Completed: "text-bg-primary" },
    };
  },
  computed: {
    openCount() {
      return this.treks.filter((t) => t.status === "Open").length;
    },
    active() {
      return this.bookings.filter((b) => b.status === "Booked");
    },
    completedCount() {
      return this.bookings.filter((b) => b.status === "Completed").length;
    },
  },
  async created() {
    try {
      this.treks = (await api("/api/user/treks")).treks;
      this.bookings = (await api("/api/user/bookings")).bookings;
    } catch (e) {
      this.error = e.message;
    }
    this.loaded = true;
  },
  template: `
    <div class="container py-4">
      <h1 class="h4 fw-bold mb-3">Dashboard</h1>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div class="row g-3 mb-4">
        <div class="col-12 col-md-4">
          <div class="card border-0 shadow-sm"><div class="card-body"><div class="text-muted small">Open treks</div><div class="display-6 fw-bold">{{ openCount }}</div></div></div>
        </div>
        <div class="col-12 col-md-4">
          <div class="card border-0 shadow-sm"><div class="card-body"><div class="text-muted small">Active bookings</div><div class="display-6 fw-bold">{{ active.length }}</div></div></div>
        </div>
        <div class="col-12 col-md-4">
          <div class="card border-0 shadow-sm"><div class="card-body"><div class="text-muted small">Completed treks</div><div class="display-6 fw-bold">{{ completedCount }}</div></div></div>
        </div>
      </div>

      <div class="d-flex flex-wrap gap-2 mb-4">
        <a href="#/user-treks" class="btn btn-brand">Available treks</a>
        <a href="#/user-bookings" class="btn btn-brand">My bookings</a>
        <a href="#/user-profile" class="btn btn-brand">Profile</a>
      </div>

      <h2 class="h5 fw-bold mb-3">Your active treks</h2>
      <div v-if="loaded && !active.length" class="card border-0 shadow-sm">
        <div class="card-body text-muted">No active treks. Book one from Available treks.</div>
      </div>
      <div v-if="active.length" class="card border-0 shadow-sm">
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Trek</th>
                <th>Location</th>
                <th>Dates</th>
                <th>Trek status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="booking in active" :key="booking.id">
                <td class="fw-semibold">{{ booking.trek_name }}</td>
                <td>{{ booking.location }}</td>
                <td class="text-nowrap">{{ booking.start_date }} to {{ booking.end_date }}</td>
                <td><span class="badge rounded-pill" :class="badges[booking.trek_status]">{{ booking.trek_status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `,
};
