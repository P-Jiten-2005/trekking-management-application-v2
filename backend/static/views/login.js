const LoginView = {
  emits: ["logged-in"],
  data() {
    return { email: "", password: "", error: "", busy: false };
  },
  methods: {
    async submit() {
      this.busy = true;
      this.error = "";
      try {
        this.$emit("logged-in", await api("/api/login", "POST", { email: this.email, password: this.password }));
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
  },
  template: `
    <div class="auth-page">
      <div class="auth-card card border-0 shadow-lg">
        <div class="card-body p-4 p-md-5">
          <h1 class="brand h3 mb-1">TrekBase</h1>
          <p class="text-muted mb-4">Log in to plan, book and lead treks.</p>
          <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
          <form @submit.prevent="submit">
            <div class="form-floating mb-3">
              <input v-model="email" type="email" class="form-control" id="email" placeholder="Email" required>
              <label for="email">Email</label>
            </div>
            <div class="form-floating mb-4">
              <input v-model="password" type="password" class="form-control" id="password" placeholder="Password" required>
              <label for="password">Password</label>
            </div>
            <button class="btn btn-brand w-100 py-2" :disabled="busy">{{ busy ? "Logging in..." : "Log in" }}</button>
          </form>
          <p class="text-center small mt-4 mb-0">New trekker? <a href="#/register">Create an account</a></p>
        </div>
      </div>
    </div>
  `,
};
