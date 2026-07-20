<template>
  <div class="min-h-screen bg-gray-50">
    <header class="bg-white border-b border-gray-200">
      <div class="max-w-4xl mx-auto px-4 py-4 flex items-center justify-between">
        <div class="flex items-center gap-4">
          <button @click="$router.back()" class="p-2 hover:bg-gray-100 rounded-lg">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/>
            </svg>
          </button>
          <h1 class="text-xl font-bold text-gray-800">健康档案</h1>
        </div>
        <router-link to="/chat" class="text-blue-500 hover:text-blue-600">返回对话</router-link>
      </div>
    </header>

    <main class="max-w-4xl mx-auto px-4 py-8">
      <el-tabs v-model="activeTab">
        <el-tab-pane label="基本信息" name="basic">
          <div class="bg-white rounded-xl p-6 shadow-sm">
            <el-form :model="profile" label-width="100px" class="max-w-xl">
              <el-form-item label="年龄">
                <el-input-number v-model="profile.age" :min="0" :max="150"/>
              </el-form-item>
              <el-form-item label="性别">
                <el-select v-model="profile.gender" placeholder="请选择">
                  <el-option label="男" value="male"/>
                  <el-option label="女" value="female"/>
                  <el-option label="其他" value="other"/>
                </el-select>
              </el-form-item>
              <el-form-item label="血型">
                <el-select v-model="profile.blood_type" placeholder="请选择">
                  <el-option label="A型" value="A"/>
                  <el-option label="B型" value="B"/>
                  <el-option label="O型" value="O"/>
                  <el-option label="AB型" value="AB"/>
                </el-select>
              </el-form-item>
              <el-form-item label="身高(cm)">
                <el-input-number v-model="profile.height" :min="0" :max="300"/>
              </el-form-item>
              <el-form-item label="体重(kg)">
                <el-input-number v-model="profile.weight" :min="0" :max="500"/>
              </el-form-item>
              <el-form-item label="吸烟状况">
                <el-select v-model="profile.smoking_status" placeholder="请选择">
                  <el-option label="不吸烟" value="never"/>
                  <el-option label="偶尔吸烟" value="occasional"/>
                  <el-option label="经常吸烟" value="regular"/>
                  <el-option label="已戒烟" value="former"/>
                </el-select>
              </el-form-item>
              <el-form-item label="饮酒状况">
                <el-select v-model="profile.drinking_status" placeholder="请选择">
                  <el-option label="不饮酒" value="never"/>
                  <el-option label="偶尔饮酒" value="occasional"/>
                  <el-option label="经常饮酒" value="regular"/>
                  <el-option label="已戒酒" value="former"/>
                </el-select>
              </el-form-item>
              <el-form-item label="家族病史">
                <el-input v-model="profile.family_history" type="textarea" rows="3" placeholder="请描述家族病史"/>
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="saveProfile" :loading="saving">保存</el-button>
              </el-form-item>
            </el-form>
          </div>
        </el-tab-pane>

        <el-tab-pane label="过敏史" name="allergies">
          <div class="bg-white rounded-xl p-6 shadow-sm">
            <div class="mb-4">
              <el-button type="primary" @click="showAllergyDialog = true">添加过敏</el-button>
            </div>
            <el-table :data="allergies" stripe>
              <el-table-column prop="allergen" label="过敏原"/>
              <el-table-column prop="severity" label="严重程度">
                <template #default="{ row }">
                  <el-tag :type="getSeverityType(row.severity)">{{ row.severity || '未填写' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column prop="reaction" label="反应症状"/>
              <el-table-column label="操作" width="100">
                <template #default="{ row }">
                  <el-button type="danger" text @click="deleteAllergy(row.id)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>

        <el-tab-pane label="慢性病" name="diseases">
          <div class="bg-white rounded-xl p-6 shadow-sm">
            <div class="mb-4">
              <el-button type="primary" @click="showDiseaseDialog = true">添加慢性病</el-button>
            </div>
            <el-table :data="diseases" stripe>
              <el-table-column prop="disease_name" label="疾病名称"/>
              <el-table-column prop="diagnosis_date" label="诊断日期"/>
              <el-table-column prop="status" label="状态"/>
              <el-table-column label="操作" width="100">
                <template #default="{ row }">
                  <el-button type="danger" text @click="deleteDisease(row.id)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>

        <el-tab-pane label="用药记录" name="medications">
          <div class="bg-white rounded-xl p-6 shadow-sm">
            <div class="mb-4">
              <el-button type="primary" @click="showMedicationDialog = true">添加用药</el-button>
            </div>
            <el-table :data="medications" stripe>
              <el-table-column prop="medication_name" label="药物名称"/>
              <el-table-column prop="dosage" label="剂量"/>
              <el-table-column prop="frequency" label="频率"/>
              <el-table-column label="状态" width="80">
                <template #default="{ row }">
                  <el-tag :type="row.is_active ? 'success' : 'info'" size="small">{{ row.is_active ? '在用' : '停用' }}</el-tag>
                </template>
              </el-table-column>
              <el-table-column label="操作" width="100">
                <template #default="{ row }">
                  <el-button type="danger" text @click="deleteMedication(row.id)">删除</el-button>
                </template>
              </el-table-column>
            </el-table>
          </div>
        </el-tab-pane>
      </el-tabs>
    </main>

    <!-- 添加过敏对话框 -->
    <el-dialog v-model="showAllergyDialog" title="添加过敏记录" width="500px">
      <el-form :model="allergyForm" label-width="100px">
        <el-form-item label="过敏原" required>
          <el-input v-model="allergyForm.allergen" placeholder="如：青霉素、花粉"/>
        </el-form-item>
        <el-form-item label="严重程度">
          <el-select v-model="allergyForm.severity">
            <el-option label="轻度" value="mild"/>
            <el-option label="中度" value="moderate"/>
            <el-option label="重度" value="severe"/>
          </el-select>
        </el-form-item>
        <el-form-item label="反应症状">
          <el-input v-model="allergyForm.reaction" type="textarea" placeholder="描述过敏反应"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAllergyDialog = false">取消</el-button>
        <el-button type="primary" @click="addAllergy">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加慢性病对话框 -->
    <el-dialog v-model="showDiseaseDialog" title="添加慢性病" width="500px">
      <el-form :model="diseaseForm" label-width="100px">
        <el-form-item label="疾病名称" required>
          <el-input v-model="diseaseForm.disease_name"/>
        </el-form-item>
        <el-form-item label="诊断日期">
          <el-date-picker v-model="diseaseForm.diagnosis_date" type="date" value-format="YYYY-MM-DD"/>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="diseaseForm.status">
            <el-option label="活跃" value="active"/>
            <el-option label="已控制" value="managed"/>
            <el-option label="已痊愈" value="resolved"/>
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDiseaseDialog = false">取消</el-button>
        <el-button type="primary" @click="addDisease">确定</el-button>
      </template>
    </el-dialog>

    <!-- 添加用药对话框 -->
    <el-dialog v-model="showMedicationDialog" title="添加用药记录" width="500px">
      <el-form :model="medicationForm" label-width="100px">
        <el-form-item label="药物名称" required>
          <el-input v-model="medicationForm.medication_name"/>
        </el-form-item>
        <el-form-item label="剂量">
          <el-input v-model="medicationForm.dosage" placeholder="如：500mg"/>
        </el-form-item>
        <el-form-item label="频率">
          <el-input v-model="medicationForm.frequency" placeholder="如：每日3次"/>
        </el-form-item>
        <el-form-item label="是否在用">
          <el-switch v-model="medicationForm.is_active"/>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showMedicationDialog = false">取消</el-button>
        <el-button type="primary" @click="addMedication">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import api from '@/api'

const activeTab = ref('basic')
const saving = ref(false)
const profile = reactive<any>({})
const allergies = ref<any[]>([])
const diseases = ref<any[]>([])
const medications = ref<any[]>([])

const showAllergyDialog = ref(false)
const showDiseaseDialog = ref(false)
const showMedicationDialog = ref(false)

const allergyForm = reactive({ allergen: '', severity: '', reaction: '' })
const diseaseForm = reactive({ disease_name: '', diagnosis_date: '', status: 'active' })
const medicationForm = reactive({ medication_name: '', dosage: '', frequency: '', is_active: true })

function getSeverityType(severity?: string) {
  const map: Record<string, any> = { mild: 'success', moderate: 'warning', severe: 'danger' }
  return map[severity || ''] || 'info'
}

async function loadProfile() {
  try {
    const res = await api.get('/api/health/profile')
    Object.assign(profile, res.data)
    allergies.value = res.data.allergies || []
    diseases.value = res.data.chronic_diseases || []
    medications.value = res.data.medications || []
  } catch {
    // 档案不存在
  }
}

async function saveProfile() {
  saving.value = true
  try {
    await api.post('/api/health/profile', profile)
    ElMessage.success('保存成功')
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || '保存失败')
  } finally {
    saving.value = false
  }
}

async function addAllergy() {
  if (!allergyForm.allergen) return
  const res = await api.post('/api/health/allergies', allergyForm)
  allergies.value.push(res.data)
  showAllergyDialog.value = false
  Object.assign(allergyForm, { allergen: '', severity: '', reaction: '' })
  ElMessage.success('添加成功')
}

async function deleteAllergy(id: number) {
  await api.delete(`/api/health/allergies/${id}`)
  allergies.value = allergies.value.filter(a => a.id !== id)
  ElMessage.success('删除成功')
}

async function addDisease() {
  if (!diseaseForm.disease_name) return
  const res = await api.post('/api/health/diseases', diseaseForm)
  diseases.value.push(res.data)
  showDiseaseDialog.value = false
  Object.assign(diseaseForm, { disease_name: '', diagnosis_date: '', status: 'active' })
  ElMessage.success('添加成功')
}

async function deleteDisease(id: number) {
  await api.delete(`/api/health/diseases/${id}`)
  diseases.value = diseases.value.filter(d => d.id !== id)
  ElMessage.success('删除成功')
}

async function addMedication() {
  if (!medicationForm.medication_name) return
  const res = await api.post('/api/health/medications', medicationForm)
  medications.value.push(res.data)
  showMedicationDialog.value = false
  Object.assign(medicationForm, { medication_name: '', dosage: '', frequency: '', is_active: true })
  ElMessage.success('添加成功')
}

async function deleteMedication(id: number) {
  await api.delete(`/api/health/medications/${id}`)
  medications.value = medications.value.filter(m => m.id !== id)
  ElMessage.success('删除成功')
}

onMounted(loadProfile)
</script>
