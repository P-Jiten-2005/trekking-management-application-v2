const AdminStaffView = {
  components: { AdminSidebar },
  data() {
    return {
      staff: [],
      loaded: false,
      form: null,
      editingId: null,
      error: "",
      success: "",
      busy: false,
      badges: { active: "text-bg-success", deactivated: "text-bg-secondary", blacklisted: "text-bg-danger" },
    };
  },
  created() {
    this.load();
  },
  methods: {
    async load() {
      try {
        this.staff = (await api("/api/admin/staff")).staff;
      } catch (e) {
        this.error = e.message;
      }
      this.loaded = true;
    },
    // Makes one API call, then reloads the list and shows the result
    async run(path, method, body, message) {
      this.busy = true;
      this.error = "";
      this.success = "";
      try {
        await api(path, method, body);
        this.success = message;
        this.form = null;
        await this.load();
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
    openCreate() {
      this.editingId = null;
      this.form = { name: "", email: "", password: "", phone: "", experience_years: null, specialization: "" };
    },
    openEdit(member) {
      this.editingId = member.id;
      this.form = { name: member.name, phone: member.phone, experience_years: member.experience_years, specialization: member.specialization };
    },
    save() {
      // An empty experience box is sent as null, not as "", so the server reads it as not given
      const body = { ...this.form, experience_years: this.form.experience_years === "" ? null : this.form.experience_years };
      if (this.editingId) return this.run(`/api/admin/staff/${this.editingId}`, "PUT", body, "Staff updated");
      return this.run("/api/admin/staff", "POST", body, "Staff created");
    },
  },
  template: `
    <div class="container py-4">
      <div class="row g-4">
        <admin-sidebar active="staff" />
        <section class="col-12 col-md-9 col-lg-10">
          <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
            <h1 class="h4 fw-bold mb-0">Staff</h1>
            <button class="btn btn-brand" :disabled="busy" @click="openCreate">New staff member</button>
          </div>
          <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
          <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

          <div v-if="form" class="card border-0 shadow-sm mb-4">
            <div class="card-body">
              <h2 class="h5 mb-3">{{ editingId ? "Edit staff member" : "New staff member" }}</h2>
              <form class="row g-3" @submit.prevent="save">
                <div class="col-md-6">
                  <label class="form-label" for="staff-name">Name</label>
                  <input id="staff-name" v-model="form.name" class="form-control" required>
                </div>
                <div v-if="!editingId" class="col-md-6">
                  <label class="form-label" for="staff-email">Email</label>
                  <input id="staff-email" v-model="form.email" type="email" class="form-control" required>
                </div>
                <div v-if="!editingId" class="col-md-6">
                  <label class="form-label" for="staff-password">Password</label>
                  <input id="staff-password" v-model="form.password" type="password" class="form-control" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="staff-phone">Phone</label>
                  <input id="staff-phone" v-model="form.phone" class="form-control">
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="staff-experience">Experience (years)</label>
                  <input id="staff-experience" v-model.number="form.experience_years" type="number" min="0" class="form-control">
                </div>
                <div class="col-12">
                  <label class="form-label" for="staff-specialization">Specialization</label>
                  <input id="staff-specialization" v-model="form.specialization" class="form-control">
                </div>
                <div class="col-12 d-flex gap-2">
                  <button class="btn btn-brand" :disabled="busy">{{ busy ? "Saving..." : "Save" }}</button>
                  <button type="button" class="btn btn-outline-secondary" @click="form = null">Cancel</button>
                </div>
              </form>
            </div>
          </div>

          <div v-if="loaded && !staff.length" class="card border-0 shadow-sm">
            <div class="card-body text-center text-muted py-5">No staff yet. Add the first staff member, then assign them to treks.</div>
          </div>
          <div v-if="staff.length" class="card border-0 shadow-sm">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Phone</th>
                    <th>Experience</th>
                    <th>Specialization</th>
                    <th>Treks</th>
                    <th>Status</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="member in staff" :key="member.id">
                    <td class="fw-semibold">{{ member.name }}</td>
                    <td>{{ member.email }}</td>
                    <td>{{ member.phone || "-" }}</td>
                    <td>{{ member.experience_years ?? "-" }}</td>
                    <td>{{ member.specialization || "-" }}</td>
                    <td>{{ member.trek_count }}</td>
                    <td><span class="badge rounded-pill" :class="badges[member.status]">{{ member.status }}</span></td>
                    <td class="text-nowrap text-end">
                      <button class="btn btn-sm btn-outline-secondary" :disabled="busy" @click="openEdit(member)">Edit</button>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </section>
      </div>
    </div>
  `,
};
