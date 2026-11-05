const UserProfileView = {
  props: ["user"],
  emits: ["user-updated"],
  data() {
    return { name: "", phone: "", email: "", error: "", success: "", busy: false };
  },
  async created() {
    try {
      const me = (await api("/api/me")).user;
      this.name = me.name;
      this.phone = me.phone || "";
      this.email = me.email;
    } catch (e) {
      this.error = e.message;
    }
  },
  methods: {
    async save() {
      this.busy = true;
      this.error = "";
      this.success = "";
      try {
        this.success = (await api("/api/user/profile", "PUT", { name: this.name, phone: this.phone })).message;
        this.$emit("user-updated", { ...this.user, name: this.name.trim() });
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
  },
  template: `
    <div class="container py-4" style="max-width: 36rem">
      <h1 class="h4 fw-bold mb-3">Profile</h1>
      <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
      <div v-if="success" class="alert alert-success py-2">{{ success }}</div>
      <div class="card border-0 shadow-sm">
        <form class="card-body" @submit.prevent="save">
          <div class="mb-3">
            <label class="form-label" for="name">Name</label>
            <input v-model="name" class="form-control" id="name" required>
          </div>
          <div class="mb-3">
            <label class="form-label" for="phone">Phone</label>
            <input v-model="phone" class="form-control" id="phone">
          </div>
          <div class="mb-3">
            <label class="form-label" for="email">Email</label>
            <input :value="email" class="form-control" id="email" disabled>
          </div>
          <button class="btn btn-brand" :disabled="busy">Save</button>
          <a href="#/user-dashboard" class="btn btn-outline-secondary ms-2">Back</a>
        </form>
      </div>
    </div>
  `,
};
