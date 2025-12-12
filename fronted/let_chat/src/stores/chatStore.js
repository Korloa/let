import { defineStore } from 'pinia';
import { ref, reactive, computed } from 'vue';

export const useChatStore = defineStore('chat', () => {
  const isRightBarOpen = ref(false);
  const isLeftBarOpen = ref(true);
  const isNewChat = ref(true);
  const chatHistory = ref([]);

  const chatTitle = ref('新聊天');

  //Model

  const modelList = reactive(
    [
      {
        key: 'let-text-v1',
        name: 'Let V1 20D31M',
        desc: '第一代Let系列的文本模型',
        types: ['chat'],
        selected: false,
        valid: true,
        main: true
      },
      {
        key: 'let-text-enh-love',
        name: 'Let V1 embed Love',
        desc: '在第一代模型基础上嵌入了私人聊天记录',
        types: ['chat','encrypt'],
        selected: false,
        valid: true,
        main: false
      },
      {
        key: 'let-version-v1',
        name: 'Let-VL v1',
        desc: '第一代Let系列的多模态模型',
        types: ['chat','version'],
        selected: false,
        valid: false,
        main: false
      }
    ]
  )

  const mainModel = computed(()=>{
    return modelList.find(model=> model.main === true);
  })

  const currentModel = computed(()=>{
    return modelList.find(model=> model.selected === true)
  })

  const resetModel = () =>{
    modelList.forEach(model => {
      model.selected = model != mainModel.value.key
    });
    currentModel.value.key = mainModel.value.key
  }

  const selectModel = (modelKey) =>{
    const model = modelList.find(m=> m.key===modelKey);
    if(!model){
      console.warn(`模型 ${modelKey} 不存在`);
      return;
    }
    if(!model.valid){
      console.warn(`模型 ${modelKey} 尚不可用`);
      return;
    }

    modelList.forEach((model)=>{
      model.selected = model.key === modelKey;
    })
    currentModel.value.key = modelKey;
    console.log(`已切换到模型 ${modelKey} `);
  }
  
  // 应用模式，只能是 "picture" | "word" | "code" | "none"
  const appMode = ref('none');
  
  // 定义每种模式对应的结构体
  const pictureState = reactive({
    text: '图片模式'
  });
  
  const wordState = reactive({
    text: '长文模式'
  });
  
  const codeState = reactive({
    text: '代码模式'
  });
  
  const noneState = reactive({
    text: '空'
  });
  
  // 计算属性，根据当前模式返回对应的结构体
  const currentModeContent = computed(() => {
    switch (appMode.value) {
      case 'picture':
        return pictureState;
      case 'word':
        return wordState;
      case 'code':
        return codeState;
      case 'none':
      default:
        return noneState;
    }
  });
  
  // 切换应用模式的方法
  const setAppMode = (mode) => {
    const validModes = ['picture', 'word', 'code', 'none'];
    if (validModes.includes(mode)) {
      appMode.value = mode;
    } else {
      console.warn(`Invalid mode: ${mode}. Must be one of: ${validModes.join(', ')}`);
    }
  };
  
  // 重置当前模式状态的方法
  const resetCurrentModeState = () => {
    const mode = appMode.value;
    switch (mode) {
      case 'picture':
        Object.assign(pictureState, {
          text: '图片模式'
        });
        break;
      case 'word':
        Object.assign(wordState, {
          text: '长文模式'
        });
        break;
      case 'code':
        Object.assign(codeState, {
          text: '代码模式'
        });
        break;
      case 'none':
        Object.assign(noneState, {
          text: '空'
        });
        break;
    }
  };

  return {
    //Right 
    isRightBarOpen,
    appMode,
    pictureState,
    wordState,
    codeState,
    noneState,
    currentModeContent,
    setAppMode,
    resetCurrentModeState,

    //Left
    isLeftBarOpen,

    //Main
    chatTitle,
    isNewChat,
    chatHistory,

    //Model
    currentModel,
    mainModel,
    modelList,
    resetModel,
    selectModel
  };
});