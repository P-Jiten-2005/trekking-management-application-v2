const AdminTreksView = {
  components: { AdminSidebar },
  data() {
    return {
      treks: [],
      loaded: false,
      form: null,
      editingId: null,
      assignTrek: null,
      assignStaffId: null,
      staffOptions: [],
      error: "",
      success: "",
      busy: false,
      badges: { Pending: "text-bg-warning", Approved: "badge-approved", Open: "text-bg-success", Closed: "text-bg-secondary", Completed: "text-bg-primary" },
    };
  },
  created() {
    this.load();
  },
  methods: {
    async load() {
      try {
        this.treks = (await api("/api/admin/treks")).treks;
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
        this.assignTrek = null;
        await this.load();
      } catch (e) {
        this.error = e.message;
      }
      this.busy = false;
    },
    openCreate() {
      this.editingId = null;
      this.assignTrek = null;
      this.form = { name: "", location: "", difficulty: "Easy", total_slots: 10, start_date: "", end_date: "", description: "", instructions: "" };
    },
    openEdit(trek) {
      this.editingId = trek.id;
      this.assignTrek = null;
      this.form = { ...trek };
    },
    async openAssign(trek) {
      this.form = null;
      this.assignTrek = trek;
      this.assignStaffId = null;
      try {
        this.staffOptions = (await api("/api/admin/staff")).staff;
      } catch (e) {
        this.error = e.message;
      }
    },
    assign() {
      return this.run(`/api/admin/treks/${this.assignTrek.id}/assign`, "POST", { staff_id: this.assignStaffId }, "Staff assigned");
    },
    save() {
      if (this.editingId) return this.run(`/api/admin/treks/${this.editingId}`, "PUT", this.form, "Trek updated");
      return this.run("/api/admin/treks", "POST", this.form, "Trek created");
    },
    approve(trek) {
      return this.run(`/api/admin/treks/${trek.id}/approve`, "POST", undefined, "Trek approved");
    },
    remove(trek) {
      if (confirm(`Delete ${trek.name}?`)) return this.run(`/api/admin/treks/${trek.id}`, "DELETE", undefined, "Trek deleted");
    },
  },
  template: `
    <div class="container py-4">
      <div class="row g-4">
        <admin-sidebar active="treks" />
        <section class="col-12 col-md-9 col-lg-10">
          <div class="d-flex flex-wrap justify-content-between align-items-center gap-2 mb-3">
            <h1 class="h4 fw-bold mb-0">Treks</h1>
            <button class="btn btn-brand" :disabled="busy" @click="openCreate">New trek</button>
          </div>
          <div v-if="error" class="alert alert-danger py-2">{{ error }}</div>
          <div v-if="success" class="alert alert-success py-2">{{ success }}</div>

          <div v-if="form" class="card border-0 shadow-sm mb-4">
            <div class="card-body">
              <h2 class="h5 mb-3">{{ editingId ? "Edit trek" : "New trek" }}</h2>
              <form class="row g-3" @submit.prevent="save">
                <div class="col-md-6">
                  <label class="form-label" for="trek-name">Name</label>
                  <input id="trek-name" v-model="form.name" class="form-control" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="trek-location">Location</label>
                  <input id="trek-location" v-model="form.location" class="form-control" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="trek-difficulty">Difficulty</label>
                  <select id="trek-difficulty" v-model="form.difficulty" class="form-select" required>
                    <option>Easy</option>
                    <option>Moderate</option>
                    <option>Hard</option>
                  </select>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="trek-slots">Total slots</label>
                  <input id="trek-slots" v-model.number="form.total_slots" type="number" min="0" class="form-control" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="trek-start">Start date</label>
                  <input id="trek-start" v-model="form.start_date" type="date" class="form-control" required>
                </div>
                <div class="col-md-6">
                  <label class="form-label" for="trek-end">End date</label>
                  <input id="trek-end" v-model="form.end_date" type="date" class="form-control" required>
                </div>
                <div class="col-12">
                  <label class="form-label" for="trek-description">Description</label>
                  <textarea id="trek-description" v-model="form.description" class="form-control" rows="2"></textarea>
                </div>
                <div class="col-12">
                  <label class="form-label" for="trek-instructions">Instructions</label>
                  <textarea id="trek-instructions" v-model="form.instructions" class="form-control" rows="2"></textarea>
                </div>
                <div class="col-12 d-flex gap-2">
                  <button class="btn btn-brand" :disabled="busy">{{ busy ? "Saving..." : "Save" }}</button>
                  <button type="button" class="btn btn-outline-secondary" @click="form = null">Cancel</button>
                </div>
              </form>
            </div>
          </div>

          <div v-if="assignTrek" class="card border-0 shadow-sm mb-4">
            <div class="card-body">
              <h2 class="h5 mb-3">Assign staff to {{ assignTrek.name }}</h2>
              <p v-if="!staffOptions.length" class="text-muted mb-3">No staff yet. Add one on the Staff page first.</p>
              <form class="row g-3" @submit.prevent="assign">
                <div class="col-md-6">
                  <label class="form-label" for="assign-staff">Staff member</label>
                  <select id="assign-staff" v-model="assignStaffId" class="form-select" required>
                    <option :value="null" disabled>Choose a staff member</option>
                    <option v-for="member in staffOptions" :key="member.id" :value="member.id">{{ member.name }}</option>
                  </select>
                </div>
                <div class="col-12 d-flex gap-2">
                  <button class="btn btn-brand" :disabled="busy || !assignStaffId">{{ busy ? "Assigning..." : "Assign" }}</button>
                  <button type="button" class="btn btn-outline-secondary" @click="assignTrek = null">Cancel</button>
                </div>
              </form>
            </div>
          </div>

          <div v-if="loaded && !treks.length" class="card border-0 shadow-sm">
            <div class="card-body text-center text-muted py-5">No treks yet. Create the first one to get started.</div>
          </div>
          <div v-if="treks.length" class="card border-0 shadow-sm">
            <div class="table-responsive">
              <table class="table table-hover align-middle mb-0">
                <thead class="table-light">
                  <tr>
                    <th>Name</th>
                    <th>Location</th>
                    <th>Difficulty</th>
                    <th>Dates</th>
                    <th>Days</th>
                    <th>Slots left</th>
                    <th>Staff</th>
                    <th>Status</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="trek in treks" :key="trek.id">
                    <td class="fw-semibold">{{ trek.name }}</td>
                    <td>{{ trek.location }}</td>
                    <td>{{ trek.difficulty }}</td>
                    <td class="text-nowrap">{{ trek.start_date }} to {{ trek.end_date }}</td>
                    <td>{{ trek.duration_days }}</td>
                    <td>{{ trek.available_slots }} / {{ trek.total_slots }}</td>
                    <td>{{ trek.staff_name || "Unassigned" }}</td>
                    <td><span class="badge rounded-pill" :class="badges[trek.status]">{{ trek.status }}</span></td>
                    <td class="text-end">
                      <button v-if="trek.status === 'Pending'" class="btn btn-sm btn-brand me-1" :disabled="busy" @click="approve(trek)">Approve</button>
                      <button class="btn btn-sm btn-outline-secondary me-1" :disabled="busy" @click="openAssign(trek)">Assign staff</button>
                      <button class="btn btn-sm btn-outline-secondary me-1" :disabled="busy" @click="openEdit(trek)">Edit</button>
                      <button class="btn btn-sm btn-outline-danger" :disabled="busy" @click="remove(trek)">Delete</button>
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
