from keras.utils import to_categorical
import numpy as np
import os
from sklearn.model_selection import train_test_split
import json
from keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from tensorflow.keras.layers import Conv1D
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.layers import Dropout
from tensorflow.keras.layers import Bidirectional,MaxPooling1D



from keras.callbacks import TensorBoard,Callback
log_dir = os.path.join('Logs')
tb_callback = TensorBoard(log_dir=log_dir)
MODULE_ACTION="./data/module_action.json"
sequence_length = 40
def load_data():
    with open("./data/actions.json", 'r', encoding='utf-8') as f:
        data = json.load(f)
    actions = data.get('actions', [])
    DATA_PATH = os.path.join('手势数据集')  # 用正确的引号


    label_map = {label:num for num, label in enumerate(actions)}
    sequences, labels = [], []
    for action in actions:
        action_path = os.path.join(DATA_PATH, action)
        if os.path.exists(action_path):
            sequence_count = len([f for f in os.listdir(action_path)
                                  if os.path.isdir(os.path.join(action_path, f)) and f.isdigit()])
            for sequence in range(sequence_count):
                window = []
                for frame_num in range(sequence_length):
                    res = np.load(os.path.join(DATA_PATH, action, str(sequence), "{}.npy".format(frame_num)))
                    window.append(res)
                sequences.append(window)
                labels.append(label_map[action])

    X = np.array(sequences)
    print(X.shape)
    y = to_categorical(labels).astype(int)
    indices = np.random.permutation(len(X))
    X = X[indices]
    y = y[indices]
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.05)
    return X_train, X_test, y_train, y_test, actions


def save_actions(actions):
    """保存动作列表到文件"""
    try:
        with open(MODULE_ACTION, 'w', encoding='utf-8') as f:
            json.dump( actions, f, ensure_ascii=False, indent=2)
        print(f"动作列表已保存到: {MODULE_ACTION}")
    except Exception as e:
        print(f"保存动作文件时出错: {e}")

def load_actions():
    """从文件加载已有的动作列表，返回完整字典"""
    if os.path.exists(MODULE_ACTION):
        try:
            with open(MODULE_ACTION, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 直接返回整个JSON数据
                return data
        except Exception as e:
            print(f"加载动作文件时出错: {e}")
            return {}
    return {}

def train(epoch, batch_size, lr, model_name, progress_callback=None):
    """原有的训练函数，添加进度回调支持"""
    X_train, X_test, y_train, y_test, actions = load_data()
    # 原有的模型创建代码...
    model = Sequential([
        Conv1D(64, kernel_size=5, activation='relu', input_shape=(sequence_length, X_train.shape[2])),
        MaxPooling1D(2),
        Dropout(0.2),
        Bidirectional(LSTM(64, return_sequences=True, activation='tanh')),
        Dropout(0.2),
        Bidirectional(LSTM(128, return_sequences=True, activation='tanh')),
        Dropout(0.2),
        Bidirectional(LSTM(64, return_sequences=False, activation='tanh')),
        Dense(128, activation='relu'),
        Dense(64, activation='relu'),
        Dense(len(actions), activation='softmax')
    ])


    model.compile(optimizer=Adam(learning_rate=lr),
                  loss='categorical_crossentropy',
                  metrics=['categorical_accuracy'])

    # 修正进度回调（有错误）
    class SimpleProgressCallback(Callback):
        def __init__(self, total_epochs, callback_func=None):
            super().__init__()
            self.total_epochs = total_epochs
            self.callback_func = callback_func

        def on_epoch_end(self, epoch, logs=None):
            if self.callback_func:
                current_epoch = epoch + 1
                progress = (current_epoch / self.total_epochs) * 100  # 修正：使用self.total_epochs
                self.callback_func(current_epoch, self.total_epochs, progress, logs)

    # 训练时添加回调
    callbacks = []
    if progress_callback:
        callbacks.append(SimpleProgressCallback(epoch, progress_callback))

    history = model.fit(
        X_train, y_train,
        validation_data=(X_test, y_test),
        epochs=epoch,
        batch_size=batch_size,
        callbacks=callbacks,
        verbose=0 if progress_callback else 1  # 如果有回调就关闭默认输出
    )

    # 原有的评估和保存代码...
    train_loss, train_acc = model.evaluate(X_train, y_train, verbose=0)  # 改为verbose=0避免输出干扰
    test_loss, test_accuracy = model.evaluate(X_test, y_test, verbose=0)

    print("-" * 30)
    print(f"测试集: {actions}")
    print("-" * 30)
    print(f"测试集准确率: {test_accuracy:.2%}")
    print(f"测试集损失: {test_loss:.4f}")
    print(f"训练集准确率: {train_acc:.2%}")
    print(f"训练集损失: {train_loss:.4f}")
    model_name=model_name+".h5"
    model.save(f'./models/{model_name}')
    print("模型已保存到-", model_name)
    model_act=load_actions()
    model_act[model_name]=actions
    save_actions(model_act)

    # 需要返回history！
    return train_loss, train_acc, test_loss, test_accuracy, history.history