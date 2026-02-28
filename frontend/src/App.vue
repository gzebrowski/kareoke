<template>
  <div class="min-h-screen bg-gray-900 text-white flex flex-col items-center py-10 overflow-hidden">
    <h1 class="text-4xl font-bold text-pink-500 mb-8">AI Karaoke Maker</h1>

    <!-- Upload Section -->
    <div v-if="!currentSong" class="w-full max-w-md bg-gray-800 p-6 rounded-xl shadow-lg">
      <h2 class="text-xl mb-4 font-semibold">Upload an MP3</h2>
      
      <input type="file" @change="onFileChange" accept="audio/mp3, audio/mpeg, audio/wav" 
        class="block w-full text-sm text-gray-400
        file:mr-4 file:py-2 file:px-4
        file:rounded file:border-0
        file:text-sm file:font-semibold
        file:bg-pink-600 file:text-white
        hover:file:bg-pink-500
        mb-4 cursor-pointer" />

      <button @click="uploadSong" :disabled="!file || uploading"
        class="w-full bg-pink-600 hover:bg-pink-500 disabled:bg-gray-600 text-white font-bold py-2 px-4 rounded transition-colors flex justify-center items-center">
        <span v-if="uploading">Processing... This takes a few mins.</span>
        <span v-else>Make Karaoke</span>
      </button>

      <div class="mt-8 border-t border-gray-700 pt-4">
        <h3 class="text-lg font-medium mb-3">Your Songs</h3>
        <p v-if="loadingSongs" class="text-sm text-gray-400">Loading...</p>
        <ul v-else class="space-y-2">
          <li v-for="song in songsList" :key="song.id" class="flex justify-between items-center bg-gray-700 p-2 rounded">
            <span class="truncate pr-4">{{ song.title }}</span>
            <button @click="loadSong(song.id)" class="text-sm bg-pink-600 px-3 py-1 rounded hover:bg-pink-500">Play</button>
          </li>
        </ul>
      </div>
    </div>

    <!-- Player Section -->
    <div v-else class="w-full max-w-3xl flex flex-col items-center flex-1 h-[80vh]">
      <button @click="currentSong = null" class="mb-4 text-pink-400 hover:text-pink-300 self-start">
        &larr; Back to menu
      </button>
      
      <div class="mb-6 w-full text-center flex-shrink-0">
        <h2 class="text-2xl font-bold truncate">{{ currentSong.title }}</h2>
      </div>

      <div class="w-full bg-gray-800 p-6 rounded-xl shadow-lg flex-1 flex flex-col min-h-0 relative">
        <div class="flex-1 overflow-y-auto w-full flex flex-col items-center justify-start space-y-4 px-4 py-8 lyrics-container" ref="lyricsContainer">
            <div 
              v-for="(word, index) in words" 
              :key="index"
              class="text-4xl font-bold transition-all duration-300 text-center"
              :class="{
                'text-pink-500 scale-125': isCurrentWord(word),
                'text-gray-300': !isCurrentWord(word) && isPastWord(word),
                'text-gray-600': !isCurrentWord(word) && !isPastWord(word)
              }"
            >
              {{ word.text }}
            </div>
            <div v-if="!words.length" class="text-gray-500 text-xl italic">
              No lyrics found for this song.
            </div>
        </div>

        <div class="mt-6 w-full flex-shrink-0">
          <audio ref="audioPlayer" :src="currentSong.instrumental_url" controls class="w-full rounded-lg" @timeupdate="onTimeUpdate" autoplay></audio>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import axios from 'axios'

const file = ref(null)
const uploading = ref(false)
const songsList = ref([])
const loadingSongs = ref(false)

const currentSong = ref(null)
const audioPlayer = ref(null)
const lyricsContainer = ref(null)
const currentTime = ref(0)

const words = computed(() => {
  if (!currentSong.value?.lyrics?.segments) return []
  
  const allWords = []
  currentSong.value.lyrics.segments.forEach(segment => {
    if (segment.words) {
      allWords.push(...segment.words)
    } else {
      allWords.push({
        text: segment.text,
        start: segment.start,
        end: segment.end
      })
    }
  })
  return allWords
})

const isCurrentWord = (word) => {
  return currentTime.value >= (word.start || 0) && currentTime.value <= (word.end || 0)
}

const isPastWord = (word) => {
  return currentTime.value > (word.end || 0)
}

const onFileChange = (e) => {
  file.value = e.target.files[0]
}

const fetchSongs = async () => {
  loadingSongs.value = true
  try {
    const res = await axios.get('/api/list_songs/')
    songsList.value = res.data.songs || []
  } catch (error) {
    console.error("Error loading songs", error)
  }
  loadingSongs.value = false
}

const uploadSong = async () => {
  if (!file.value) return
  uploading.value = true
  const formData = new FormData()
  formData.append('audio_file', file.value)
  
  try {
    const res = await axios.post('/api/upload_song/', formData)
    if (res.data.status === 'success') {
      await fetchSongs()
      loadSong(res.data.song_id)
    }
  } catch (error) {
    console.error("Upload failed", error)
    alert("Upload failed. Check console.")
  }
  uploading.value = false
}

const loadSong = async (id) => {
  try {
    const res = await axios.get(`/api/get_song/${id}/`)
    if (res.data.status === 'success') {
      currentSong.value = res.data
      currentTime.value = 0
    }
  } catch (error) {
    console.error("Error loading song data", error)
    alert("Could not load song.")
  }
}

const onTimeUpdate = (e) => {
  currentTime.value = e.target.currentTime
  
  // Auto-scroll
  if (lyricsContainer.value) {
     const activeEl = lyricsContainer.value.querySelector('.text-pink-500');
     if (activeEl) {
       activeEl.scrollIntoView({ behavior: 'smooth', block: 'center' })
     }
  }
}

onMounted(() => {
  fetchSongs()
})
</script>

<style>
.lyrics-container::-webkit-scrollbar { width: 8px; }
.lyrics-container::-webkit-scrollbar-track { background: #1f2937; }
.lyrics-container::-webkit-scrollbar-thumb { background-color: #ec4899; border-radius: 10px; }
</style>

