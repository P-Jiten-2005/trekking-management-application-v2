const RegisterView = {
  data() {
    return { form: { name: "", email: "", phone: "", password: "" }, error: "", done: false, busy: false };
  },
  methods: {
    async submit() {
      this.busy = true;
      this.error = "";
      try {
        await api("/api/register", "POST", this.form);
        this.done = true;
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
          <h1 class="brand h3 mb-1">Join TrekBase</h1>
          <p class="text-muted mb-4">Create a trekker account to book your next trail.</p>
          <div v-if="done" class="alert alert-success">Account created. <a href="#/login" class="alert-link">Log in now</a></div>
          <template v-else>
            <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
            <form @submit.prevent="submit">
              <div class="form-floating mb-3">
                <input v-model="form.name" class="form-control" id="name" placeholder="Name" required>
                <label for="name">Full name</label>
              </div>
              <div class="form-floating mb-3">
                <input v-model="form.email" type="email" class="form-control" id="email" placeholder="Email" required>
                <label for="email">Email</label>
              </div>
              <div class="form-floating mb-3">
                <input v-model="form.phone" type="tel" class="form-control" id="phone" placeholder="Phone">
                <label for="phone">Phone (optional)</label>
              </div>
              <div class="form-floating mb-4">
                <input v-model="form.password" type="password" class="form-control" id="password" placeholder="Password" required>
                <label for="password">Password</label>
              </div>
              <button class="btn btn-brand w-100 py-2" :disabled="busy">{{ busy ? "Creating..." : "Create account" }}</button>
            </form>
          </template>
          <p class="text-center small mt-4 mb-0">Already have an account? <a href="#/login">Log in</a></p>
        </div>
      </div>
    </div>
  `,
};
