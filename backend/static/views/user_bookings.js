const UserBookingsView = {
  data() {
    return {
      bookings: [],
      loaded: false,
      error: "",
      success: "",
      busy: false,
      badges: { Booked: "text-bg-success", Cancelled: "text-bg-secondary", Completed: "text-bg-primary" },
      trekBadges: { Pending: "text-bg-warning", Approved: "badge-approved", Open: "text-bg-success", Closed: "text-bg-secondary", Completed: "text-bg-primary" },
    };
  },
  computed: {
    active() {
      return this.bookings.filter((b) => b.status === "Booked");
    },
    history() {
      return this.bookings.filter((b) => b.status !== "Booked");
    },
  },
  created() {
    this.load();
  },
  methods: {
    async load() {
      try {
        this.bookings = (await api("/api/user/bookings")).bookings;
      } catch (e) {
        this.error = e.message;
      }
      this.loaded = true;
    },
    async cancel(booking) {
      this.busy = true;
      this.error = "";
      this.success = "";
      try {
        await api(`/api/user/bookings/${booking.id}/cancel`, "POST");
        this.success = `Cancelled your booking for ${booking.trek_name}`;
        await this.load();
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
  },
  template: `
    <div class="container py-4">
      <h1 class="h4 fw-bold mb-3">My bookings</h1>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

      <h2 class="h5 fw-bold mb-3">Active</h2>
      <div v-if="loaded && !active.length" class="card border-0 shadow-sm mb-4">
        <div class="card-body text-muted">No active bookings. Book a trek from Available treks.</div>
      </div>
      <div v-if="active.length" class="card border-0 shadow-sm mb-4">
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Trek</th>
                <th>Location</th>
                <th>Dates</th>
                <th>Booked on</th>
                <th>Status</th>
                <th>Trek status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="booking in active" :key="booking.id">
                <td class="fw-semibold">{{ booking.trek_name }}</td>
                <td>{{ booking.location }}</td>
                <td class="text-nowrap">{{ booking.start_date }} to {{ booking.end_date }}</td>
                <td class="text-nowrap">{{ booking.booking_date }}</td>
                <td><span class="badge rounded-pill" :class="badges[booking.status]">{{ booking.status }}</span></td>
                <td><span class="badge rounded-pill" :class="trekBadges[booking.trek_status]">{{ booking.trek_status }}</span></td>
                <td class="text-end">
                  <button class="btn btn-sm btn-outline-danger" :disabled="busy" @click="cancel(booking)">Cancel</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <h2 class="h5 fw-bold mb-3">History</h2>
      <div v-if="loaded && !history.length" class="card border-0 shadow-sm">
        <div class="card-body text-muted">No past bookings yet.</div>
      </div>
      <div v-if="history.length" class="card border-0 shadow-sm">
        <div class="table-responsive">
          <table class="table table-hover align-middle mb-0">
            <thead class="table-light">
              <tr>
                <th>Trek</th>
                <th>Location</th>
                <th>Dates</th>
                <th>Booked on</th>
                <th>Status</th>
                <th>Trek status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="booking in history" :key="booking.id">
                <td class="fw-semibold">{{ booking.trek_name }}</td>
                <td>{{ booking.location }}</td>
                <td class="text-nowrap">{{ booking.start_date }} to {{ booking.end_date }}</td>
                <td class="text-nowrap">{{ booking.booking_date }}</td>
                <td><span class="badge rounded-pill" :class="badges[booking.status]">{{ booking.status }}</span></td>
                <td><span class="badge rounded-pill" :class="trekBadges[booking.trek_status]">{{ booking.trek_status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  `,
};
