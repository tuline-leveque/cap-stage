import { ref } from 'vue'

export function useError() {
  const error = ref('')
  async function run(task: () => Promise<void>): Promise<void> {
    error.value = ''
    try {
      await task()
    } catch (e) {
      error.value = (e as Error).message
    }
  }
  return { error, run }
}
