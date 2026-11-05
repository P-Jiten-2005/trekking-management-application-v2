const HomeView = {
  props: ["user"],
  emits: ["logout"],
  async created() {
    try {
      await api("/api/me");
    } catch {
      this.$emit("logout");
    }
  },
  template: `
    <div>
      <section class="hero">
        <div class="container py-5">
          <p class="text-uppercase small fw-semibold opacity-75 mb-2">{{ user.role }} dashboard</p>
          <h1 class="display-6 fw-bold">Welcome, {{ user.name }}</h1>
        </div>
      </section>
      <div class="container py-4">
        <div class="card border-0 shadow-sm">
          <div class="card-body text-muted">
            Your dashboard is being built. Treks, bookings and reports appear here in the next milestones.
            <div v-if="user.role === 'admin'" class="mt-3">
              <a href="#/admin-treks" class="btn btn-brand me-2">Manage treks</a>
              <a href="#/admin-staff" class="btn btn-brand">Manage staff</a>
            </div>
            <div v-if="user.role === 'staff'" class="mt-3">
              <a href="#/staff-treks" class="btn btn-brand">My treks</a>
            </div>
            <div v-if="user.role === 'user'" class="mt-3">
              <a href="#/user-treks" class="btn btn-brand me-2">Available treks</a>
              <a href="#/user-bookings" class="btn btn-brand">My bookings</a>
            </div>
          </div>
        </div>
      </div>
    </div>
  `,
};
